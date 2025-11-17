"""Leaderboard view."""

from __future__ import annotations

from textwrap import dedent

from ..base import HtmlSection


LEADERBOARD_SECTION = HtmlSection(
    name="leaderboard",
    markup=dedent(
        """
        <section class="surface" data-view="leaderboard">
          <header class="leaderboard__header">
            <div>
              <h2 class="screen-title">导师得分榜</h2>
              <p class="title-sub">查看正式评审结束后的最终成绩排名</p>
            </div>
            <button class="btn btn-secondary" data-action="show-select">返回评审</button>
          </header>
          <table class="scoreboard" id="final-scoreboard">
            <thead>
              <tr>
                <th>排名</th>
                <th>导师</th>
                <th>院系 / 职务</th>
                <th>已选学生</th>
                <th>累计得分</th>
                <th>状态</th>
              </tr>
            </thead>
            <tbody></tbody>
          </table>
        </section>
        """
    ).strip(),
)

__all__ = ["LEADERBOARD_SECTION"]
