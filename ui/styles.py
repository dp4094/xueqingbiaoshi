"""Global CSS blocks for the application."""

from __future__ import annotations

from textwrap import dedent

GLOBAL_STYLES = dedent(
    """
    :root {
        color-scheme: light;
        --bg-window: #e8eef8;
        --bg-panel: #ffffff;
        --bg-panel-alt: #f5f8ff;
        --border-subtle: rgba(15, 23, 42, 0.08);
        --border-strong: rgba(15, 23, 42, 0.12);
        --shadow-soft: 0 20px 40px rgba(15, 23, 42, 0.08);
        --shadow-hover: 0 24px 48px rgba(37, 99, 235, 0.18);
        --primary: #1d4ed8;
        --primary-dark: #153e9f;
        --primary-soft: rgba(29, 78, 216, 0.12);
        --success: #0f9d58;
        --danger: #dc2626;
        --text-main: #0f172a;
        --text-muted: #5b6b83;
        --radius-xl: 28px;
        --radius-lg: 20px;
        --radius-md: 14px;
    }

    *, *::before, *::after {
        box-sizing: border-box;
    }

    html, body {
        margin: 0;
        min-height: 100%;
        font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
        background: linear-gradient(180deg, #eef3ff 0%, #f7f9ff 30%, #f4f6fb 100%);
        color: var(--text-main);
    }

    body {
        display: flex;
        flex-direction: column;
    }

    button {
        font-family: inherit;
    }

    a {
        color: inherit;
        text-decoration: none;
    }

    .app-shell {
        flex: 1;
        display: flex;
        flex-direction: column;
        padding: 48px 64px 64px;
        gap: 36px;
    }

    .surface {
        background: var(--bg-panel);
        border-radius: var(--radius-xl);
        box-shadow: var(--shadow-soft);
        padding: 48px 64px;
    }

    .management__header,
    .leaderboard__header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 16px;
        margin-bottom: 32px;
    }

    .title-main {
        margin: 0;
        font-size: 36px;
        font-weight: 800;
        color: var(--primary);
    }

    .title-sub {
        margin-top: 12px;
        font-size: 18px;
        color: var(--text-muted);
        line-height: 1.6;
    }

    .hero-actions {
        margin-top: 32px;
        display: flex;
        gap: 16px;
    }

    .btn {
        border: none;
        border-radius: 999px;
        padding: 12px 28px;
        font-size: 16px;
        font-weight: 600;
        cursor: pointer;
        transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
    }

    .btn-primary {
        background: var(--primary);
        color: #fff;
        box-shadow: 0 12px 24px rgba(29, 78, 216, 0.25);
    }

    .btn-primary:hover {
        transform: translateY(-2px);
        background: var(--primary-dark);
        box-shadow: 0 16px 30px rgba(29, 78, 216, 0.32);
    }

    .btn-secondary {
        background: rgba(15, 23, 42, 0.07);
        color: var(--text-main);
    }

    .btn-secondary:hover {
        background: rgba(15, 23, 42, 0.12);
    }

    .screen-title {
        font-size: 30px;
        font-weight: 700;
        margin: 0 0 24px;
        color: var(--primary);
    }

    .panel-grid {
        display: grid;
        gap: 24px;
    }

    .mentor-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
        gap: 24px;
    }

    .mentor-card {
        background: var(--bg-panel);
        border-radius: var(--radius-lg);
        padding: 26px;
        border: 1px solid var(--border-subtle);
        box-shadow: 0 20px 40px rgba(15, 23, 42, 0.05);
        display: flex;
        flex-direction: column;
        gap: 18px;
    }

    .mentor-card.highlight {
        border-color: var(--primary);
        box-shadow: var(--shadow-hover);
    }

    .mentor-meta h4 {
        margin: 0;
        font-size: 20px;
        font-weight: 700;
    }

    .mentor-meta p {
        margin: 4px 0 0;
        color: var(--text-muted);
        line-height: 1.5;
    }

    .badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 600;
        background: var(--primary-soft);
        color: var(--primary);
    }

    .badge.success {
        background: rgba(15, 157, 88, 0.12);
        color: var(--success);
    }

    .badge.danger {
        background: rgba(220, 38, 38, 0.12);
        color: var(--danger);
    }

    .scoreboard {
        width: 100%;
        border-collapse: collapse;
        background: var(--bg-panel);
        border-radius: var(--radius-lg);
        overflow: hidden;
        box-shadow: 0 20px 40px rgba(15, 23, 42, 0.08);
    }

    .scoreboard thead {
        background: var(--primary-soft);
        color: var(--primary);
    }

    .scoreboard th,
    .scoreboard td {
        padding: 16px 18px;
        font-size: 15px;
        text-align: left;
        border-bottom: 1px solid var(--border-subtle);
    }

    .scoreboard tbody tr:last-child td {
        border-bottom: none;
    }

    .data-layout {
        display: grid;
        gap: 24px;
        grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    }

    .form-card {
        background: var(--bg-panel);
        border-radius: var(--radius-lg);
        padding: 28px;
        box-shadow: 0 16px 32px rgba(15, 23, 42, 0.08);
        display: flex;
        flex-direction: column;
        gap: 18px;
    }

    .form-card__actions {
        margin-top: 4px;
        display: inline-flex;
        gap: 12px;
        flex-wrap: wrap;
    }

    .form-card h3 {
        margin: 0;
        font-size: 20px;
        color: var(--primary);
    }

    label {
        display: flex;
        flex-direction: column;
        gap: 6px;
        font-weight: 600;
        color: var(--text-muted);
        font-size: 14px;
    }

    input[type="text"], textarea, select {
        border-radius: 12px;
        border: 1px solid rgba(15, 23, 42, 0.1);
        padding: 10px 14px;
        font-size: 15px;
        transition: border 0.2s ease, box-shadow 0.2s ease;
        font-family: inherit;
    }

    input[type="text"]:focus,
    textarea:focus,
    select:focus {
        outline: none;
        border-color: var(--primary);
        box-shadow: 0 0 0 3px rgba(29, 78, 216, 0.18);
    }

    .entity-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 14px;
    }

    .entity-table th,
    .entity-table td {
        padding: 12px 14px;
        border-bottom: 1px solid rgba(15, 23, 42, 0.09);
    }

    .actions-inline {
        display: inline-flex;
        gap: 12px;
        font-weight: 600;
    }

    .actions-inline button {
        background: none;
        border: none;
        color: var(--primary);
        cursor: pointer;
        padding: 0;
    }

    .actions-inline button.delete {
        color: var(--danger);
    }

    .tabs {
        display: inline-flex;
        gap: 12px;
        background: rgba(255, 255, 255, 0.6);
        padding: 12px;
        border-radius: 999px;
        box-shadow: 0 12px 24px rgba(15, 23, 42, 0.06);
    }

    .tab {
        border: none;
        background: rgba(15, 23, 42, 0.08);
        padding: 10px 22px;
        border-radius: 999px;
        font-size: 15px;
        font-weight: 600;
        cursor: pointer;
    }

    .tab.active {
        background: var(--primary);
        color: #fff;
        box-shadow: 0 10px 20px rgba(29, 78, 216, 0.25);
    }

    .toast {
        position: fixed;
        right: 42px;
        bottom: 38px;
        padding: 16px 22px;
        border-radius: 18px;
        background: var(--bg-panel);
        box-shadow: 0 16px 40px rgba(15, 23, 42, 0.14);
        font-size: 15px;
        min-width: 260px;
        display: none;
    }

    .toast.show {
        display: block;
    }

    [data-view] {
        display: none;
    }

    [data-view].active {
        display: block;
    }


    .selection__header {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        gap: 24px;
        flex-wrap: wrap;
    }

    .selection__filter {
        display: flex;
        flex-direction: column;
        gap: 6px;
        font-size: 14px;
        color: var(--text-muted);
    }

    .selection__filter select {
        border-radius: 10px;
        border: 1px solid var(--border-subtle);
        padding: 8px 12px;
        font-size: 15px;
        background: #fff;
        min-width: 200px;
    }

    .selection__actions {
        display: flex;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
    }

    .mentor-grid-wrapper {
        margin: 32px 0;
        display: flex;
        flex-direction: column;
        gap: 20px;
    }

    .mentor-grid-header {
        display: flex;
        flex-direction: column;
        gap: 6px;
    }

    .mentor-grid {
        display: grid;
        gap: 20px;
        grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    }

    .mentor-grid__empty {
        grid-column: 1 / -1;
        text-align: center;
        padding: 40px 0;
        color: var(--text-muted);
    }

    .selection-stage {
        display: none;
    }

    .selection-stage.active {
        display: block;
    }

    .selection-stage[hidden] {
        display: none !important;
    }

    .mentor-card {
        position: relative;
        border-radius: var(--radius-md);
        border: 1px solid var(--border-subtle);
        background: var(--bg-panel-alt);
        padding: 20px 22px;
        cursor: pointer;
        display: flex;
        flex-direction: column;
        gap: 14px;
        transition: transform 0.18s ease, box-shadow 0.18s ease;
        text-align: left;
        outline: none;
    }

    .mentor-card__title {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 12px;
    }

    .mentor-card__name {
        font-size: 18px;
        font-weight: 700;
        color: var(--text-main);
    }

    .mentor-card__status {
        font-size: 13px;
        padding: 4px 12px;
        border-radius: 999px;
        background: rgba(15, 23, 42, 0.08);
        color: var(--text-muted);
        flex-shrink: 0;
    }

    .mentor-card__status.progress {
        background: rgba(250, 204, 21, 0.2);
        color: #c05621;
    }

    .mentor-card__status.success {
        background: rgba(15, 157, 88, 0.2);
        color: var(--success);
    }

    .mentor-card__meta {
        display: flex;
        flex-direction: column;
        gap: 6px;
        color: var(--text-muted);
        font-size: 14px;
        line-height: 1.5;
    }

    .mentor-card__footer {
        display: flex;
        flex-direction: column;
        gap: 4px;
        font-size: 14px;
        color: var(--text-main);
    }

    .mentor-card:hover {
        transform: translateY(-4px);
        box-shadow: var(--shadow-hover);
    }

    .mentor-card.active {
        border-color: var(--primary);
        box-shadow: 0 0 0 3px rgba(29, 78, 216, 0.18);
    }

    .mentor-overview {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 24px;
        background: var(--bg-panel-alt);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        padding: 24px 28px;
        margin-bottom: 24px;
    }

    .mentor-overview__profile {
        display: flex;
        align-items: center;
        gap: 20px;
        flex: 1;
    }

    .mentor-overview__avatar {
        width: 110px;
        height: 110px;
        border-radius: 26px;
        background: rgba(37, 99, 235, 0.12);
        display: flex;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        flex-shrink: 0;
    }

    .mentor-overview__avatar img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }

    .mentor-overview__avatar-fallback {
        font-size: 36px;
        font-weight: 700;
        color: var(--primary);
    }

    .mentor-overview__info {
        display: flex;
        flex-direction: column;
        gap: 6px;
        flex: 1;
    }

    .mentor-overview__info h3 {
        margin: 0;
        font-size: 22px;
        color: var(--text-main);
    }

    .mentor-overview__info p {
        margin: 0;
        color: var(--text-muted);
        font-size: 14px;
        line-height: 1.6;
    }

    .mentor-overview__stats {
        display: flex;
        gap: 16px;
        font-size: 14px;
        color: var(--text-main);
    }

    .mentor-overview__actions {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
        justify-content: flex-end;
    }

    .mentor-overview__actions .btn {
        min-width: 140px;
    }

    .selected-detail__history {
        display: flex;
        flex-direction: column;
        gap: 12px;
        margin: 20px 0 12px;
    }

    .selected-detail__history-tabs {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
    }

    .selected-detail__history-tabs .history-tab {
        font-size: 13px;
        padding: 6px 18px;
        border-radius: 999px;
    }

    .selected-detail__history-buttons {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
    }

    .selected-detail__history-buttons button {
        border: 1px solid var(--border-subtle);
        background: #fff;
        color: var(--text-main);
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 13px;
        cursor: pointer;
        transition: background 0.18s ease, color 0.18s ease, box-shadow 0.18s ease;
    }

    .selected-detail__history-buttons button:hover {
        background: var(--primary-soft);
        color: var(--primary);
    }

    .selected-detail__history-buttons button.active {
        background: var(--primary);
        color: #fff;
        box-shadow: 0 6px 18px rgba(29, 78, 216, 0.25);
    }

    .selected-detail__history-empty {
        color: var(--text-muted);
        font-size: 14px;
    }

    .selection__subheading {
        margin: 0 0 12px;
        font-size: 20px;
        color: var(--primary);
    }

    .carousel {
        margin-top: 24px;
        background: var(--bg-panel);
        border-radius: var(--radius-lg);
        box-shadow: 0 24px 40px rgba(15, 23, 42, 0.08);
        padding: 24px;
        display: flex;
        flex-direction: column;
        gap: 18px;
    }

    .carousel__viewport {
        display: flex;
        flex-wrap: wrap;
        gap: 24px;
        align-items: stretch;
    }

    .carousel__photo-frame {
        width: 320px;
        height: 320px;
        border-radius: 20px;
        overflow: hidden;
        background: linear-gradient(135deg, rgba(37, 99, 235, 0.18), rgba(79, 70, 229, 0.08));
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }

    .carousel__photo-frame img {
        width: 100%;
        height: 100%;
        object-fit: contain;
        background: #fff;
    }

    .carousel__info {
        flex: 1 1 280px;
        display: flex;
        flex-direction: column;
        gap: 16px;
        justify-content: space-between;
    }

    .carousel__info h3 {
        margin: 0;
        font-size: 24px;
    }

    .carousel__info p {
        margin: 0;
        color: var(--text-muted);
    }

    .carousel__profile {
        display: grid;
        gap: 12px;
        grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    }

    .carousel__profile-item {
        background: var(--bg-panel-alt);
        border-radius: 12px;
        padding: 10px 12px;
        border: 1px solid var(--border-subtle);
        font-size: 13px;
        color: var(--text-muted);
        line-height: 1.4;
    }

    .carousel__profile-item strong {
        display: block;
        color: var(--text-main);
        margin-bottom: 4px;
    }

    .carousel__controls {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
        justify-content: center;
    }

    .selected-detail {
        margin-top: 32px;
        padding: 24px;
        border-radius: var(--radius-lg);
        background: var(--bg-panel);
        border: 1px solid var(--border-subtle);
        box-shadow: 0 20px 40px rgba(15, 23, 42, 0.08);
        display: flex;
        flex-direction: column;
        gap: 20px;
    }

    .selected-detail__empty {
        text-align: center;
        color: var(--text-muted);
        font-size: 15px;
    }

    .selected-detail__head {
        display: flex;
        gap: 20px;
        align-items: center;
        flex-wrap: wrap;
    }

    .selected-detail__photo {
        width: 120px;
        height: 120px;
        border-radius: 24px;
        background: var(--bg-panel-alt);
        border: 1px solid var(--border-subtle);
        display: flex;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        flex-shrink: 0;
    }

    .selected-detail__photo img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }

    .selected-detail__photo-fallback {
        font-size: 32px;
        font-weight: 700;
        color: var(--primary);
    }

    .selected-detail__summary p {
        margin: 4px 0;
        color: var(--text-muted);
        font-size: 15px;
    }

    .selected-detail__grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 18px;
    }

    .selected-card {
        border-radius: var(--radius-md);
        border: 1px solid var(--border-subtle);
        background: var(--bg-panel-alt);
        padding: 18px 20px;
        display: flex;
        flex-direction: column;
        gap: 12px;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.06);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }

    .selected-card__header {
        display: flex;
        justify-content: space-between;
        gap: 10px;
        align-items: baseline;
    }

    .selected-card__title {
        font-size: 15px;
        font-weight: 600;
        color: var(--text-main);
    }

    .selected-card__points {
        font-size: 13px;
        color: var(--text-muted);
        white-space: nowrap;
    }

    .selected-card__value {
        font-size: 15px;
        line-height: 1.6;
        color: var(--text-main);
        min-height: 54px;
        margin: 0;
    }

    .selected-card__value.masked {
        color: var(--text-muted);
        font-style: italic;
    }

    .selected-card__status {
        font-size: 13px;
        font-weight: 600;
        padding: 6px 12px;
        border-radius: 999px;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(15, 23, 42, 0.06);
        color: var(--text-muted);
    }

    .selected-card__status.status--correct {
        background: rgba(15, 157, 88, 0.15);
        color: var(--success);
    }

    .selected-card__status.status--incorrect {
        background: rgba(220, 38, 38, 0.15);
        color: var(--danger);
    }

    .selected-card__actions {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
    }

    .selected-card__btn {
        flex: 1 1 90px;
        border: none;
        border-radius: 999px;
        padding: 10px 0;
        font-size: 14px;
        font-weight: 600;
        cursor: pointer;
        transition: transform 0.18s ease, box-shadow 0.18s ease, opacity 0.18s ease;
        color: #fff;
    }

    .selected-card__btn.success {
        background: var(--success);
    }

    .selected-card__btn.danger {
        background: var(--danger);
    }

    .selected-card__btn:disabled {
        opacity: 0.5;
        cursor: not-allowed;
        box-shadow: none;
    }

    .selected-detail__nav {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
    }

    .carousel__details {
        margin-top: 16px;
        padding: 20px;
        border-radius: var(--radius-lg);
        background: var(--bg-panel);
        border: 1px solid var(--border-subtle);
    }

    .selection__roster {
        margin-top: 32px;
        display: flex;
        flex-direction: column;
        gap: 12px;
    }

    .selection__roster-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        flex-wrap: wrap;
    }

    .selection__table-wrapper {
        border-radius: var(--radius-lg);
        box-shadow: 0 16px 32px rgba(15, 23, 42, 0.05);
        max-height: 360px;
        overflow-x: auto;
        overflow-y: auto;
    }

    .selection__table {
        min-width: 1400px;
        border-collapse: separate;
        border-spacing: 0;
    }

    .selection__table tbody td {
        font-size: 14px;
        white-space: nowrap;
    }

    .selection__table .muted {
        text-align: center;
    }

    .selection__scoreboard {
        margin-top: 36px;
    }

    .panel {
        background: var(--bg-panel);
        border-radius: var(--radius-lg);
        padding: 24px;
        border: 1px solid var(--border-subtle);
        box-shadow: 0 16px 32px rgba(15, 23, 42, 0.04);
    }

    .panel-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
    }

    .panel-title {
        margin: 0;
        font-size: 18px;
        font-weight: 700;
        color: var(--primary);
    }

    .muted {
        color: var(--text-muted);
    }

    .scoreboard-table {
        width: 100%;
        border-collapse: collapse;
        background: var(--bg-panel);
        border-radius: var(--radius-lg);
        overflow: hidden;
        box-shadow: 0 18px 36px rgba(15, 23, 42, 0.08);
    }

    .scoreboard-table th,
    .scoreboard-table td {
        padding: 14px 16px;
        font-size: 14px;
        border-bottom: 1px solid var(--border-subtle);
        text-align: left;
    }

    .scoreboard-table tbody tr:last-child td {
        border-bottom: none;
    }

    .detail-list {
        display: flex;
        flex-direction: column;
        gap: 12px;
    }

    .detail-item {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        padding: 12px 16px;
        border-radius: 12px;
        border: 1px solid var(--border-subtle);
        background: var(--bg-panel-alt);
    }

    .detail-actions {
        display: inline-flex;
        align-items: center;
        gap: 10px;
    }

    .button {
        border: none;
        border-radius: 999px;
        padding: 6px 14px;
        font-size: 13px;
        font-weight: 600;
        cursor: pointer;
        background: transparent;
        transition: background 0.18s ease, transform 0.18s ease;
    }

    .button.ghost {
        background: rgba(29, 78, 216, 0.1);
        color: var(--primary);
    }

    .button.ghost:hover {
        background: rgba(29, 78, 216, 0.18);
        transform: translateY(-1px);
    }

    .pill {
        display: inline-flex;
        align-items: center;
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 13px;
        font-weight: 600;
    }

    .pill.pending {
        background: rgba(15, 23, 42, 0.12);
        color: var(--text-muted);
    }

    .pill.success {
        background: rgba(15, 157, 88, 0.15);
        color: var(--success);
    }

    .pill.danger {
        background: rgba(220, 38, 38, 0.15);
        color: var(--danger);
    }

    .student-admin__name {
        display: inline-flex;
        align-items: center;
        gap: 12px;
        font-weight: 600;
    }

    .student-admin__avatar {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        overflow: hidden;
        background: rgba(37, 99, 235, 0.2);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }

    .student-admin__avatar img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }

    .student-admin__avatar-fallback {
        font-size: 16px;
        color: var(--primary);
    }

    @media (max-width: 1024px) {
        .app-shell {
            padding: 32px 24px 48px;
        }
        .surface {
            padding: 36px 32px;
        }
        .hero-actions {
            flex-direction: column;
            align-items: flex-start;
        }
    }
    """
)

STYLE_BLOCKS = [GLOBAL_STYLES]

__all__ = ["STYLE_BLOCKS", "GLOBAL_STYLES"]
