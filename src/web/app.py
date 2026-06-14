import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import pandas as pd
from sqlalchemy import text

from src.db.connection import get_session

st.set_page_config(
    page_title="大学专业就业追踪",
    page_icon="🎓",
    layout="wide",
)

st.title("🎓 大学专业就业追踪平台")
st.caption("数据驱动的高考志愿规划 · 数据来源：教育部 API + 软科排名")

session = get_session()

tab_stats, tab_universities, tab_majors, tab_rankings, tab_employment = st.tabs([
    "📊 总览", "🏫 大学查询", "📚 专业查询", "🏆 排名", "💼 就业分析"
])

with tab_stats:
    col1, col2, col3, col4 = st.columns(4)

    uni_count = session.execute(text("SELECT COUNT(*) FROM universities")).scalar()
    major_count = session.execute(text("SELECT COUNT(*) FROM majors")).scalar()
    rank_count = session.execute(text("SELECT COUNT(*) FROM rankings")).scalar()
    emp_count = session.execute(text("SELECT COUNT(*) FROM employments")).scalar()

    col1.metric("🏫 收录大学", f"{uni_count} 所")
    col2.metric("📚 收录专业", f"{major_count} 个")
    col3.metric("🏆 排名数据", f"{rank_count} 条")
    col4.metric("📊 就业数据", f"{emp_count} 条")

    st.subheader("大学分布")

    col_a, col_b = st.columns(2)

    with col_a:
        level_df = pd.DataFrame(
            session.execute(text(
                "SELECT level, COUNT(*) AS cnt FROM universities GROUP BY level ORDER BY cnt DESC"
            )).fetchall(),
            columns=["办学层次", "数量"],
        )
        st.bar_chart(level_df.set_index("办学层次"))

    with col_b:
        prov_df = pd.DataFrame(
            session.execute(text(
                "SELECT province, COUNT(*) AS cnt FROM universities GROUP BY province ORDER BY cnt DESC LIMIT 15"
            )).fetchall(),
            columns=["省份", "数量"],
        )
        st.bar_chart(prov_df.set_index("省份"))

    st.subheader("专业门类分布")
    cat_df = pd.DataFrame(
        session.execute(text(
            "SELECT dc.name, COUNT(m.code) AS cnt "
            "FROM discipline_categories dc "
            "LEFT JOIN majors m ON dc.code = m.category_code "
            "GROUP BY dc.code, dc.name ORDER BY cnt DESC"
        )).fetchall(),
        columns=["学科门类", "专业数量"],
    )
    st.bar_chart(cat_df.set_index("学科门类"))

    st.subheader("数据采集日志")
    log_df = pd.DataFrame(
        session.execute(text(
            "SELECT table_name, status, records_count, collected_at "
            "FROM data_sources ORDER BY collected_at DESC LIMIT 10"
        )).fetchall(),
        columns=["目标表", "状态", "记录数", "采集时间"],
    )
    st.dataframe(log_df, width="stretch", hide_index=True)

with tab_universities:
    st.subheader("大学浏览器")

    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        filter_level = st.multiselect(
            "办学层次",
            ["985", "211", "double_first_class", "provincial_key", "regular"],
            default=["985", "211"],
        )
    with col_f2:
        all_provinces = [r[0] for r in session.execute(
            text("SELECT DISTINCT province FROM universities ORDER BY province")
        ).fetchall()]
        filter_province = st.multiselect("省份", all_provinces)
    with col_f3:
        search_name = st.text_input("搜索大学名称", placeholder="输入关键词...")

    query = "SELECT name, province, city, level, type, governing_body FROM universities WHERE 1=1"
    params = {}

    if filter_level:
        levels = ",".join([f":level_{i}" for i in range(len(filter_level))])
        query += f" AND level IN ({levels})"
        for i, lv in enumerate(filter_level):
            params[f"level_{i}"] = lv
    if filter_province:
        provs = ",".join([f":prov_{i}" for i in range(len(filter_province))])
        query += f" AND province IN ({provs})"
        for i, p in enumerate(filter_province):
            params[f"prov_{i}"] = p
    if search_name:
        query += " AND name LIKE :name"
        params["name"] = f"%{search_name}%"

    query += " ORDER BY CASE level WHEN '985' THEN 1 WHEN '211' THEN 2 WHEN 'double_first_class' THEN 3 WHEN 'provincial_key' THEN 4 ELSE 5 END, name"

    result = session.execute(text(query), params).fetchall()
    df = pd.DataFrame(result, columns=["大学名称", "省份", "城市", "办学层次", "学校类型", "主管部门"])
    st.dataframe(df, width="stretch", hide_index=True, height=500)
    st.caption(f"共 {len(df)} 所大学")

with tab_majors:
    st.subheader("专业目录")

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        all_categories = [r[0] for r in session.execute(
            text("SELECT name FROM discipline_categories ORDER BY code")
        ).fetchall()]
        filter_category = st.selectbox("学科门类", ["全部"] + all_categories)
    with col_m2:
        search_major = st.text_input("搜索专业名称", placeholder="如：计算机、临床、法学...")

    query = """
        SELECT m.code, m.name, dc.name AS category, m.level
        FROM majors m
        JOIN discipline_categories dc ON m.category_code = dc.code
        WHERE 1=1
    """
    params = {}

    if filter_category != "全部":
        query += " AND dc.name = :cat"
        params["cat"] = filter_category
    if search_major:
        query += " AND m.name LIKE :name"
        params["name"] = f"%{search_major}%"

    query += " ORDER BY m.code"

    result = session.execute(text(query), params).fetchall()
    df = pd.DataFrame(result, columns=["专业代码", "专业名称", "所属门类", "层次"])
    st.dataframe(df, width="stretch", hide_index=True, height=500)
    st.caption(f"共 {len(df)} 个专业")

with tab_rankings:
    st.subheader("中国大学排名 (软科 2024)")

    col_r1, col_r2 = st.columns(2)
    with col_r1:
        rank_limit = st.slider("显示 Top N", 10, 100, 50, 10)
    with col_r2:
        rank_level_filter = st.multiselect(
            "按办学层次筛选",
            ["985", "211", "double_first_class", "all"],
            default=["all"],
        )

    rank_query = """
        SELECT r.total_rank, u.name, u.province, u.level, u.type
        FROM rankings r
        JOIN universities u ON r.university_id = u.id
        WHERE r.source = 'soft_science'
    """
    rank_params = {}
    if rank_level_filter and "all" not in rank_level_filter:
        lvls = ",".join([f":lv_{i}" for i in range(len(rank_level_filter))])
        rank_query += f" AND u.level IN ({lvls})"
        for i, lv in enumerate(rank_level_filter):
            rank_params[f"lv_{i}"] = lv
    rank_query += " ORDER BY r.total_rank LIMIT :limit"
    rank_params["limit"] = rank_limit

    rank_result = session.execute(text(rank_query), rank_params).fetchall()
    rank_df = pd.DataFrame(rank_result, columns=["排名", "大学名称", "省份", "办学层次", "学校类型"])

    st.dataframe(rank_df, width="stretch", hide_index=True, height=600)

    if not rank_df.empty:
        st.subheader("排名分布")
        col_rp1, col_rp2 = st.columns(2)
        with col_rp1:
            level_dist = rank_df["办学层次"].value_counts()
            st.bar_chart(level_dist)
        with col_rp2:
            prov_dist = rank_df["省份"].value_counts().head(10)
            st.bar_chart(prov_dist)

with tab_employment:
    st.subheader("💼 就业数据分析")

    has_data = session.execute(text("SELECT COUNT(*) FROM employments")).scalar() > 0
    if not has_data:
        st.warning("暂无就业数据，请先运行 `python scripts/run_collector.py --source employment`")
    else:
        emp_year = session.execute(text("SELECT MAX(year) FROM employments")).scalar()
        emp_unis = session.execute(text("SELECT COUNT(DISTINCT university_id) FROM employments")).scalar()
        emp_majors = session.execute(text("SELECT COUNT(DISTINCT major_code) FROM employments")).scalar()
        st.caption(f"数据年份: {emp_year} 届 | 覆盖 {emp_unis} 所大学 | {emp_majors} 个专业")

        st.subheader("🔍 US-1: 按专业查就业排名")
        col_e1, col_e2 = st.columns([1, 2])
        with col_e1:
            all_emp_majors = [r[0] for r in session.execute(
                text("SELECT DISTINCT m.name FROM employments e JOIN majors m ON e.major_code = m.code ORDER BY m.name")
            ).fetchall()]
            emp_major = st.selectbox("选择专业", all_emp_majors)
            emp_levels = st.multiselect("筛选大学层次", ["985", "211", "double_first_class"], default=["985"])
        with col_e2:
            if emp_major:
                us1_query = """
                    SELECT u.name, u.level, u.city,
                           e.employment_rate, e.avg_salary, e.postgraduate_rate, e.abroad_rate, e.total_graduates
                    FROM employments e
                    JOIN universities u ON e.university_id = u.id
                    JOIN majors m ON e.major_code = m.code
                    WHERE m.name = :major AND e.year = :year
                """
                us1_params = {"major": emp_major, "year": emp_year}
                if emp_levels:
                    lvls = ",".join([f":lv_{i}" for i in range(len(emp_levels))])
                    us1_query += f" AND u.level IN ({lvls})"
                    for i, lv in enumerate(emp_levels):
                        us1_params[f"lv_{i}"] = lv
                us1_query += " ORDER BY e.employment_rate DESC NULLS LAST"

                us1_result = session.execute(text(us1_query), us1_params).fetchall()
                if us1_result:
                    us1_df = pd.DataFrame(us1_result, columns=["大学", "层次", "城市", "就业率%", "月薪(元)", "考研率%", "出国率%", "毕业人数"])
                    st.dataframe(us1_df, width="stretch", hide_index=True)
                else:
                    st.info("该专业暂无就业数据")

        st.subheader("📍 US-2: 按地区查专业就业")
        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            emp_provinces = st.multiselect("省份", all_provinces, key="emp_prov")
        with col_r2:
            all_cats = [r[0] for r in session.execute(text("SELECT name FROM discipline_categories ORDER BY code")).fetchall()]
            emp_cat = st.selectbox("学科门类", ["全部"] + all_cats, key="emp_cat")
        with col_r3:
            sort_by = st.radio("排序", ["就业率", "薪资"], horizontal=True)

        us2_query = """
            SELECT u.name, u.level, u.city, m.name AS major,
                   e.employment_rate, e.avg_salary, e.total_graduates
            FROM employments e
            JOIN universities u ON e.university_id = u.id
            JOIN majors m ON e.major_code = m.code
            WHERE e.year = :year
        """
        us2_params = {"year": emp_year}
        if emp_provinces:
            pvs = ",".join([f":pv_{i}" for i in range(len(emp_provinces))])
            us2_query += f" AND u.province IN ({pvs})"
            for i, pv in enumerate(emp_provinces):
                us2_params[f"pv_{i}"] = pv
        if emp_cat != "全部":
            us2_query += " AND m.category_code = (SELECT code FROM discipline_categories WHERE name = :cat)"
            us2_params["cat"] = emp_cat
        order_col = "e.employment_rate DESC" if sort_by == "就业率" else "e.avg_salary DESC"
        us2_query += f" ORDER BY {order_col} NULLS LAST LIMIT 30"

        us2_result = session.execute(text(us2_query), us2_params).fetchall()
        if us2_result:
            us2_df = pd.DataFrame(us2_result, columns=["大学", "层次", "城市", "专业", "就业率%", "月薪(元)", "毕业人数"])
            st.dataframe(us2_df, width="stretch", hide_index=True)
        else:
            st.info("筛选条件无匹配数据")

        st.subheader("🎓 US-0a: 考研导向 vs 就业导向")
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.markdown("**考研率 Top 10（适合深造）**")
            pg_result = session.execute(text(
                "SELECT u.name, m.name, e.postgraduate_rate, e.employment_rate "
                "FROM employments e JOIN universities u ON e.university_id=u.id "
                "JOIN majors m ON e.major_code=m.code "
                "WHERE e.year = :year AND e.postgraduate_rate IS NOT NULL "
                "ORDER BY e.postgraduate_rate DESC LIMIT 10"
            ), {"year": emp_year}).fetchall()
            pg_df = pd.DataFrame(pg_result, columns=["大学", "专业", "考研率%", "就业率%"])
            st.dataframe(pg_df, width="stretch", hide_index=True)

        with col_g2:
            st.markdown("**本科就业率 Top 10（适合直接工作）**")
            je_result = session.execute(text(
                "SELECT u.name, m.name, e.employment_rate, e.avg_salary "
                "FROM employments e JOIN universities u ON e.university_id=u.id "
                "JOIN majors m ON e.major_code=m.code "
                "WHERE e.year = :year "
                "ORDER BY (e.employment_rate - COALESCE(e.postgraduate_rate, 0)) DESC LIMIT 10"
            ), {"year": emp_year}).fetchall()
            je_df = pd.DataFrame(je_result, columns=["大学", "专业", "就业率%", "月薪(元)"])
            st.dataframe(je_df, width="stretch", hide_index=True)

session.close()
