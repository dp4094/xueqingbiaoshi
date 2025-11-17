"""Landing view section."""

from __future__ import annotations

from textwrap import dedent

from ..base import HtmlSection


LANDING_SECTION = HtmlSection(
    name="landing",
    markup=dedent(
        """
        <section class="surface" data-view="landing">
          <h1 class="title-main">临沂大学十佳辅导员评优大赛</h1>
          <p class="title-sub">
            在这里可以快速开启导师评审流程、抽取学生并进行现场判读，也可以事先进入数据管理模块维护导师与学生资料。
          </p>
          <div class="hero-actions">
            <button class="btn btn-primary" data-action="goto-select">进入评审</button>
            <button class="btn btn-secondary" data-action="goto-management">数据管理</button>
          </div>
        </section>
        """
    ).strip(),
)

__all__ = ["LANDING_SECTION"]
