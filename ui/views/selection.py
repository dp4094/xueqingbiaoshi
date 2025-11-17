"""Mentor selection & scoring view."""

from __future__ import annotations

from textwrap import dedent

from ..base import HtmlSection


SELECTION_SECTION = HtmlSection(
    name="selection",
    markup=dedent(
        """
        <section id="section-selection" class="surface" data-view="selection">
          <header class="selection__header">
            <div>
              <h2 class="screen-title">导师评审</h2>
              <p class="title-sub">
                点击“开始抽取”后系统会快速轮播学生照片，暂停后可锁定当前学生并进入信息判读环节。
              </p>
            </div>
            <div class="selection__actions">
              <button class="btn btn-secondary" type="button" data-action="goto-landing">返回首页</button>
              <button class="btn btn-secondary" type="button" data-action="goto-management">数据管理</button>
              <button class="btn btn-primary" type="button" data-action="goto-leaderboard">查看排名</button>
            </div>
          </header>

          <div id="mentor-stage" class="selection-stage mentor-stage active">
            <div class="mentor-grid-wrapper">
              <div class="mentor-grid-header">
                <h3 class="selection__subheading">导师选择</h3>
                <p class="muted">点击一位导师以开始抽取其名下学生，状态显示当前评审进度。</p>
              </div>
              <div class="mentor-grid" id="mentor-grid">
                <div class="mentor-grid__empty">导师数据加载中...</div>
              </div>
            </div>
          </div>

          <div id="scoring-stage" class="selection-stage selection-scoring" hidden aria-hidden="true">
            <div class="mentor-overview" id="mentor-overview">
              <div class="mentor-overview__profile">
                <div class="mentor-overview__info">
                <h3 id="mentor-overview-name">--</h3>
                <p id="mentor-overview-title">--</p>
                <p id="mentor-overview-description">--</p>
                  <div class="mentor-overview__stats">
                    <span>已选学生：<strong id="mentor-overview-slots">0/0</strong></span>
                    <span>累计得分：<strong id="mentor-overview-score">0</strong> 分</span>
                  </div>
                </div>
              </div>
              <div class="mentor-overview__actions">
                <button class="btn btn-primary" type="button" data-action="start-carousel">开始频闪</button>
                <button class="btn btn-secondary" type="button" data-action="pause-carousel">暂停</button>
                <button class="btn btn-primary" type="button" data-action="select-current">选择当前学生</button>
                <button class="btn btn-secondary" type="button" data-action="return-mentor-list">返回导师列表</button>
              </div>
            </div>
            <div class="carousel">
              <div class="carousel__viewport">
                <div class="carousel__photo-frame">
                  <img id="carousel-photo" src="" alt="学生照片" />
                </div>
              </div>
            </div>

            <div class="selected-detail__history" id="selected-detail-history"></div>
            <div class="selected-detail" id="selected-student-detail">
              <div class="selected-detail__empty">暂未选中任何学生，请先启动抽取并锁定一名学生。</div>
            </div>

            <div class="selection__roster">
              <div class="selection__roster-head">
                <h3 class="selection__subheading">导师名下学生</h3>
                <label class="selection__filter">
                  <span>按导师筛选</span>
                  <select id="student-filter-select">
                    <option value="all">全部导师</option>
                  </select>
                </label>
              </div>
              <div class="selection__table-wrapper">
                <table class="scoreboard-table selection__table">
                  <thead>
                    <tr>
                      <th>学生</th>
                      <th>导师</th>
                      <th>政治面貌</th>
                      <th>年级/专业</th>
                      <th>民族</th>
                      <th>经济情况</th>
                      <th>奖学金</th>
                      <th>挂科情况</th>
                      <th>心理备注</th>
                      <th>宿舍</th>
                      <th>生源地</th>
                    </tr>
                  </thead>
                  <tbody id="selection-student-body">
                    <tr><td colspan="11" class="muted">暂无学生</td></tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <div class="panel selection__scoreboard">
            <div class="panel-header">
              <h3 class="panel-title">导师打分概览</h3>
              <span class="muted">展示当前已选学生的累计得分情况</span>
            </div>
            <table class="scoreboard-table">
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
              <tbody id="scoreboard-body">
                <tr><td colspan="6" class="muted">数据加载中...</td></tr>
              </tbody>
            </table>
          </div>
        </section>
        """
    ).strip(),
)

__all__ = ["SELECTION_SECTION"]
