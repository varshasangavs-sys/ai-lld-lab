## 1. Dependency Injection — not creating your own dependencies

__What it is:__ instead of a function or class building the things it depends on, those things are handed to it from outside. The dependency arrives as a parameter (constructor injection), rather than being constructed with `SomeClass(...)` inside the function body.

__Why it matters (real-world problem it solves):__

- __Before:__ a handler that does `client = AnthropicChat(api_key=os.getenv("ANTHROPIC_API_KEY"))` welds itself to one vendor and to the environment having a real key. Testing it means either hitting the real API or monkeypatching deep internals.
- __After:__ the handler takes `client: ChatInterface` as a parameter and never constructs one itself. A test passes in `FakeChat()`; production passes in a real adapter. The handler's code is identical either way — it only ever talks to the Day 3 interface, never a concrete class.
- __This is Day 3's payoff:__ `ChatInterface` existing is what makes injection possible at all. An interface with only one implementation isn't worth much; injection is the reason you built more than one.

## 2. FastAPI's `Depends` — injection, automated per request

__What it is:__ `Depends(get_chat_client)` as a parameter default tells FastAPI "call `get_chat_client()` for this request, then pass its return value in as `chat_client`." It's not a real default value (despite the `=` syntax) — FastAPI intercepts it before the function ever runs.

```python
@app.post("/chat")
def chat(body: ChatRequest, chat_client: ChatInterface = Depends(get_chat_client)) -> ChatResponse:
    return ChatResponse(reply=chat_client.invoke(body.message, body.system_prompt))
```

__Why it matters:__ without `Depends`, every route needing a chat client would repeat "read settings, decide provider, construct the right class" by hand. `Depends` turns that repeated wiring into "name the function that knows how," once.

__A lint false positive worth knowing about:__ `ruff`'s `B008` rule normally exists to catch a real bug — `def f(x=[])` shares one mutable list across every call, since default arguments are evaluated once at function-definition time. `Depends(get_chat_client)` *looks* identical (a function call sitting in a default), which is why `ruff` flags it — but FastAPI special-cases `Depends` instances and re-invokes the wrapped function on every single request, so the "shared mutable state" bug `B008` is guarding against can't actually happen here. The fix isn't to avoid the pattern (it's the documented, idiomatic FastAPI style) — it's to tell the linter about the exception:

```toml
[tool.ruff.lint.flake8-bugbear]
extend-immutable-calls = ["fastapi.Depends"]
```

The lesson: a lint rule catching a real class of bug can still have false positives for a specific, deliberate library pattern — the fix is a narrow, documented exemption, not disabling the rule or rewriting working idiomatic code around it.

## 3. The composition root — one file decides what's real

__What it is:__ `web/dependencies.py`'s `get_chat_client()` reads `Settings.llm_provider` and returns the matching `ChatInterface` implementation via Day 3's `ChatInterfaceFactory`. It's the only function in the entire codebase that's allowed to know all three concrete classes (`AnthropicChat`, `OpenAIChat`, `FakeChat`) exist.

```python
def get_chat_client() -> ChatInterface:
    settings = get_settings()
    api_key = ""
    if settings.llm_provider == "anthropic":
        api_key = settings.anthropic_api_key or ""
    elif settings.llm_provider == "openai":
        api_key = settings.openai_api_key or ""
    return ChatInterfaceFactory.create_chat_interface(settings.llm_provider, api_key)
```

__Why it matters:__ "composition root" is the name for this pattern — the single place, usually near the app's entry point, where abstract pieces (`ChatInterface`) get wired to concrete ones (`FakeChat` in dev, `AnthropicChat` in prod), driven entirely by config (`llm_provider` from Day 2's typed `Settings`). Add a third vendor tomorrow and exactly one function changes — every route, service, and test that depends on `ChatInterface` is untouched.

## 4. Testing a route without a real API key: `app.dependency_overrides`

__What it is:__ FastAPI lets a test replace *any* `Depends(...)`-injected function, globally, for the lifetime of the test:

```python
app.dependency_overrides[get_chat_client] = lambda: FakeChat(response="pong")
...
app.dependency_overrides.clear()
```

__Why it matters:__ this is the concrete answer to the "real-world problem" Day 4 exists to prevent — code that can't be tested without a live database or API key. The route under test never finds out it's talking to a fake; `TestClient` sends a real HTTP request through the real FastAPI routing/validation/serialization stack, and only the one dependency is swapped. That's a meaningfully stronger test than calling the handler function directly in Python, because it also proves the request/response shapes (`ChatRequest`/`ChatResponse` Pydantic models) are wired correctly.

## 5. `AppError` finally meets the web layer

__What it is:__ a FastAPI exception handler, `handle_app_error`, that catches any `AppError` (Day 2) raised anywhere during a request — including inside an injected dependency — and converts it to a JSON response using the exception's own `status_code` and `code`:

```python
@app.exception_handler(AppError)
def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"code": exc.code, "message": exc.message})
```

__Why it matters:__ Class2.md flagged this explicitly as future work: *"`status_code` is just data sitting on the exception — the future `web/` layer reads it to build the actual HTTP response."* That's exactly what happened — `core/errors.py` still doesn't import anything HTTP-related; the web layer is the only place that turns domain errors into real HTTP semantics, keeping the dependency direction pointing inward as designed from Day 2.

__Running theme across Day 4:__ every piece added today exists to put a seam between "what a route needs" and "what it's actually given" — `Depends` injects instead of constructs, the composition root is the one place allowed to choose concretely, and `dependency_overrides` proves the seam is real by swapping across it in a test. The `AppError` handler is the same idea one layer up: a route doesn't know *how* an error becomes an HTTP response, only that `AppError` does.
