# -*- coding: utf-8 -*-
"""
减重热量计算器 - Streamlit 网页版
根据个人数据、活动水平和减重目标，计算 BMR、TDEE、建议每日摄入及达到目标体重的预估天数。
"""

import math
import streamlit as st

# ============== 活动水平与系数对照表 ==============
ACTIVITY_LEVELS = {
    1: ("静坐少动，没有运动习惯", 1.2),
    2: ("每周运动1-3天", 1.375),
    3: ("每周运动3-5天", 1.55),
    4: ("每天都运动", 1.725),
    5: ("运动员", 1.9),
}


def calc_bmr(weight_kg, height_cm, age_years, is_male):
    """
    使用 Mifflin-St Jeor 方程计算基础代谢率 (BMR)。
    体重 kg，身高 cm，年龄 岁，结果 kcal/天。
    """
    base = (9.99 * weight_kg) + (6.25 * height_cm) - (4.92 * age_years)
    return base + 5 if is_male else base - 161


def calc_tdee(bmr, activity_factor):
    """每日总热量消耗 TDEE = BMR × 活动系数。"""
    return bmr * activity_factor


# ---------- 页面配置与标题 ----------
st.set_page_config(page_title="减重热量计算器", page_icon="📊", layout="centered")
st.title("📊 减重热量计算器")
st.caption("根据个人数据、活动水平和减重目标，计算 BMR、TDEE、建议每日摄入及达到目标体重的预估天数。")

# ---------- 侧边栏或主区域：收集输入 ----------
st.header("📝 填写您的信息")

col1, col2 = st.columns(2)

with col1:
    gender = st.selectbox("性别", options=["男", "女"], index=0)
    age = st.number_input("年龄（岁）", min_value=1, max_value=150, value=30, step=1)
    height = st.number_input("身高（厘米）", min_value=50.0, max_value=250.0, value=170.0, step=0.1)

with col2:
    weight_current = st.number_input("当前体重（公斤）", min_value=20.0, max_value=500.0, value=70.0, step=0.1)
    weight_target = st.number_input("目标体重（公斤）", min_value=20.0, max_value=500.0, value=65.0, step=0.1)

# 活动水平：选项列表与系数
activity_options = list(ACTIVITY_LEVELS.items())
activity_labels = [f"{desc}（系数 {factor}）" for _, (desc, factor) in activity_options]
activity_idx = st.selectbox(
    "活动水平",
    range(len(activity_labels)),
    format_func=lambda i: activity_labels[i],
    index=0,
)
activity_choice = activity_options[activity_idx][0]
activity_desc, activity_factor = ACTIVITY_LEVELS[activity_choice]

# 期望减重速率
deficit_option = st.selectbox(
    "期望减重速率（每日热量缺口）",
    options=["300 大卡/天（较温和）", "500 大卡/天（较快速）", "自定义"],
    index=0,
)
if deficit_option == "300 大卡/天（较温和）":
    calorie_deficit_per_day = 300.0
elif deficit_option == "500 大卡/天（较快速）":
    calorie_deficit_per_day = 500.0
else:
    calorie_deficit_per_day = st.number_input(
        "请输入每日热量缺口（建议 300–500 大卡）",
        min_value=100.0,
        max_value=1000.0,
        value=400.0,
        step=50.0,
    )

# ---------- 开始计算按钮 ----------
st.divider()
calc_clicked = st.button("开始计算", type="primary", use_container_width=True)

if calc_clicked:
    # 校验：目标体重应小于当前体重
    if weight_target >= weight_current:
        st.error("目标体重应小于当前体重，请修改后重新计算。")
    else:
        # ---------- 核心计算（与原程序逻辑一致） ----------
        is_male = gender == "男"
        bmr = calc_bmr(weight_current, height, age, is_male)
        tdee = calc_tdee(bmr, activity_factor)

        # 需减少的总热量：1 kg 脂肪 ≈ 7700 大卡
        total_calorie_deficit = (weight_current - weight_target) * 7700
        daily_intake = tdee - calorie_deficit_per_day
        days_needed = math.ceil(total_calorie_deficit / calorie_deficit_per_day)
        weeks_approx = round(days_needed / 7, 1)

        # ---------- 每日摄入与 BMR 检查 ----------
        if daily_intake < bmr:
            st.warning(
                "⚠️ **警告**：建议摄入量低于基础代谢，可能影响健康，请考虑设置更小的每日热量缺口。"
            )

        # ---------- 基础信息回顾 ----------
        st.subheader("📋 基础信息回顾")
        st.info(
            f"**性别** {gender} · **年龄** {age} 岁 · **身高** {height} cm · "
            f"**当前体重** {weight_current} kg · **目标体重** {weight_target} kg · "
            f"**活动水平** {activity_desc}（系数 {activity_factor}）"
        )

        # ---------- 计算结果：关键指标 ----------
        st.subheader("📈 计算结果")
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("基础代谢率 (BMR)", f"{bmr:.0f}", "大卡/天")
        with m2:
            st.metric("每日总消耗 (TDEE)", f"{tdee:.0f}", "大卡/天")
        with m3:
            st.metric("建议每日摄入", f"{daily_intake:.0f}", "大卡/天")

        st.success(
            f"为达成目标，建议您 **每日摄入约 {daily_intake:.0f} 大卡**（每日热量缺口为 **{calorie_deficit_per_day:.0f} 大卡**）。"
        )
        st.success(
            f"按此计划，您预计需要 **{days_needed} 天**（约 **{weeks_approx} 周**）达到目标体重。"
        )
