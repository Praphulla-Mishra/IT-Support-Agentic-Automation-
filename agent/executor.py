from playwright.sync_api import sync_playwright
import time
import json


def _safe_text(locator):
    try:
        return (locator.inner_text() or "").strip()
    except Exception:
        return ""


def _safe_attr(locator, name):
    try:
        return locator.get_attribute(name)
    except Exception:
        return None


def get_page_context(page):
    try:
        body_text = page.inner_text("body")
    except Exception:
        body_text = ""

    elements = []
    selectors = ["input", "button", "a", "select", "textarea", "[role='button']"]

    for sel in selectors:
        try:
            for el in page.query_selector_all(sel):
                try:
                    tag = el.evaluate("e => e.tagName.toLowerCase()")
                    text = _safe_text(el)
                    elements.append({
                        "tag": tag,
                        "id": _safe_attr(el, "id"),
                        "name": _safe_attr(el, "name"),
                        "type": _safe_attr(el, "type"),
                        "placeholder": _safe_attr(el, "placeholder"),
                        "aria_label": _safe_attr(el, "aria-label"),
                        "href": _safe_attr(el, "href"),
                        "text": text[:120],
                    })
                except Exception:
                    continue
        except Exception:
            continue

    visible_messages = []
    for sel in [".success", ".error", "#success-msg", "#error-msg", "[role='alert']"]:
        try:
            for el in page.query_selector_all(sel):
                try:
                    visible_messages.append(_safe_text(el))
                except Exception:
                    pass
        except Exception:
            pass

    context = {
        "url": page.url,
        "title": "",
        "body_text": body_text[:4000],
        "elements": elements[:80],
        "messages": visible_messages[:20],
    }

    try:
        context["title"] = page.title()
    except Exception:
        context["title"] = ""

    return context


def execute_action(page, action):
    act = action.get("action")
    target = action.get("target")
    value = action.get("value")

    if act == "goto":
        if not target:
            return {"status": "error", "message": "goto requires target"}
        page.goto(target)

    elif act in ["fill", "type"]:
        if not target:
            return {"status": "error", "message": "fill/type requires target"}
        if value is None or value == "":
            return {"status": "error", "message": f"missing value for {target}"}
        page.fill(target, str(value))

    elif act == "click":
        if not target:
            return {"status": "error", "message": "click requires target"}
        try:
            page.click(target)
        except Exception:
            if isinstance(target, str) and target.startswith("text="):
                txt = target.replace("text=", "", 1)
                page.get_by_text(txt).click()
            else:
                raise

    elif act == "select":
        if not target:
            return {"status": "error", "message": "select requires target"}
        if value is None or value == "":
            return {"status": "error", "message": f"missing select value for {target}"}
        page.select_option(target, str(value))

    elif act == "wait":
        time.sleep(1)

    elif act == "finish":
        return {"status": "finish", "message": action.get("reason", "Task completed")}

    else:
        return {"status": "error", "message": f"unknown action: {act}"}

    try:
        page.wait_for_load_state("networkidle", timeout=5000)
    except Exception:
        pass

    return {"status": "ok", "message": "action executed"}


def agent_loop(task, llm_call_fn, max_steps=15, base_url="http://localhost:8000"):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto(base_url)

        history = []
        last_state = None
        repeat_count = 0

        for step in range(max_steps):
            context = get_page_context(page)

            action = llm_call_fn(task, context, history)
            print(f"\nStep {step + 1}: {action}")

            if not action:
                history.append({
                    "step": step + 1,
                    "observation": "LLM returned no valid action"
                })
                break

            thought = action.get("thought", "")
            if thought:
                print("Thought:", thought)

            state = (
                page.url,
                action.get("action"),
                action.get("target"),
                action.get("value")
            )

            if state == last_state:
                repeat_count += 1
            else:
                repeat_count = 0

            if repeat_count >= 2:
                print("No progress detected. Stopping.")
                history.append({
                    "step": step + 1,
                    "action": action,
                    "observation": "Stopped due to repeated state/action"
                })
                break

            last_state = state

            result = execute_action(page, action)
            print("Result:", result)

            history.append({
                "step": step + 1,
                "action": action,
                "result": result,
                "state": {
                    "url": page.url,
                    "title": page.title() if hasattr(page, "title") else ""
                }
            })

            if result.get("status") == "finish":
                print("Task completed.")
                break

            if result.get("status") == "error":
                history.append({
                    "step": step + 1,
                    "feedback": result.get("message", "execution error")
                })

        browser.close()