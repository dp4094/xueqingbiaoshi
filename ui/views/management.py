"""Data management view."""

from __future__ import annotations

from textwrap import dedent

from ..base import HtmlSection


MANAGEMENT_SECTION = HtmlSection(
    name="management",
    markup=dedent(
        """
        <section class="surface" data-view="management">
          <header class="management__header">
            <div>
              <h2 class="screen-title">数据管理</h2>
              <p class="title-sub">维护导师与学生档案，支持新增、编辑或删除操作</p>
            </div>
            <button class="btn btn-secondary" data-action="goto-select">返回评审</button>
          </header>

          <div class="data-layout management__mentor-block">
            <div class="form-card">
              <h3>新增 / 编辑导师</h3>
              <form id="mentor-form">
                <input type="hidden" name="mode" value="create">
                <label>导师 ID *<input type="text" name="id" required placeholder="例如 mentor_ai"></label>
                <label>姓名 *<input type="text" name="name" required placeholder="导师姓名"></label>
                <label>职务 / 院系 *<input type="text" name="title" required placeholder="导师职务或所属院系"></label>
                <label>简介<textarea name="description" rows="4" placeholder="导师简介"></textarea></label>
                <div class="form-card__actions">
                  <button class="btn btn-primary" type="submit">保存导师</button>
                  <button class="btn btn-secondary" type="button" data-action="reset-mentor-form">重置</button>
                </div>
              </form>
            </div>

            <div class="form-card">
              <h3>导师列表</h3>
              <table class="entity-table" id="mentor-list-table">
                <thead>
                  <tr>
                    <th>导师 ID</th>
                    <th>姓名</th>
                    <th>职务</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody></tbody>
              </table>
            </div>
          </div>

          <div class="data-layout management__student-block">
            <div class="form-card">
              <h3>新增 / 编辑学生</h3>
              <form id="student-form">
                <input type="hidden" name="mode" value="create">
                <label>所属导师 *<select name="mentor_id" required id="student-mentor-select"><option value="">请选择导师</option></select></label>
                <label>学生 ID *<input type="text" name="id" required placeholder="例如 ai_s1"></label>
                <label>姓名 *<input type="text" name="name" required placeholder="学生姓名"></label>
                <label>政治面貌<input type="text" name="political_status"></label>
                <label>民族<input type="text" name="ethnicity"></label>
                <label>年级 / 专业<input type="text" name="grade_major"></label>
                <label>宿舍<input type="text" name="dorm"></label>
                <label>生源地<input type="text" name="hometown"></label>
                <label>家庭经济情况<input type="text" name="financial_status"></label>
                <label>奖助情况<input type="text" name="scholarship"></label>
                <label>挂科情况<input type="text" name="failed_courses"></label>
                <label>心理档案记录<textarea name="psychological_record" rows="3"></textarea></label>
                <label>照片文件名<input type="text" name="photo_path" placeholder="例如 student1.png"></label>
                <div class="form-card__actions">
                  <button class="btn btn-primary" type="submit">保存学生</button>
                  <button class="btn btn-secondary" type="button" data-action="reset-student-form">重置</button>
                </div>
              </form>
            </div>
            <div class="form-card">
              <h3>学生列表</h3>
              <label>筛选导师<select id="student-filter"></select></label>
              <table class="entity-table" id="student-list-table">
                <thead>
                  <tr>
                    <th>学生 ID</th>
                    <th>姓名</th>
                    <th>年级 / 专业</th>
                    <th>政治面貌</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody></tbody>
              </table>
            </div>
          </div>
        </section>
        """
    ).strip(),
)

__all__ = ["MANAGEMENT_SECTION"]
