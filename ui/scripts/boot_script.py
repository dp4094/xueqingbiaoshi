"""JavaScript fragment: boot."""

from __future__ import annotations

from textwrap import dedent

from ..base import ScriptSection

BOOT_SCRIPT = ScriptSection(
    name="boot",
    code=dedent(
        """
function isApiReady() {
  return (
    typeof window !== "undefined" &&
    window.pywebview &&
    window.pywebview.api &&
    typeof window.pywebview.api.get_initial_state === "function"
  );
}

async function waitForApiReady() {
  if (isApiReady()) {
    return;
  }
  let resolved = false;
  const handleReady = () => {
    resolved = true;
  };
  document.addEventListener("pywebviewready", handleReady, { once: true });
  for (let attempt = 0; attempt < 120; attempt += 1) {
    if (isApiReady()) {
      resolved = true;
      break;
    }
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  if (!resolved && !isApiReady()) {
    throw new Error("PyWebview API 未能在预期时间内就绪");
  }
}

async function bootstrap() {
  cacheDom();
  bindEvents();
  setView(AppState.activeView);
  try {
    await waitForApiReady();
    await loadInitialState();
  } catch (error) {
    console.error(error);
    showToast("初始化连接失败，请稍后重试", "error");
  }
}

document.addEventListener("DOMContentLoaded", bootstrap);
        """
    ).strip(),
)

__all__ = ["BOOT_SCRIPT"]
