#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Apr 12 21:04:59 2026

@author: sinying
"""

import streamlit as st
import spacy
import pandas as pd
import os
import random
from datetime import date

# --- 1. 自動語料庫產生器 (初次執行會生成 300 筆數據，作為診斷依據) ---
def generate_corpus_if_not_exists():
    filename = 'campus_corpus.csv'
    if not os.path.exists(filename):
        data = []
        actions = ["想請教加簽", "想借預報", "詢問進度", "請假事宜", "考古題參考", "專題討論"]
        polite_headers = ["您好，不好意思打擾了", "不好意思想請問", "冒昧請教一下"]
        rude_headers = ["欸", "喂", "誒", "那個誰", "快點"]
        
        for i in range(300):
            target_type = random.choice(["教授", "學長姐", "平輩"])
            rand_val = random.random()
            if rand_val > 0.6: # 高禮貌
                text = f"{random.choice(polite_headers)}，關於{random.choice(actions)}"
                label = 5
            elif rand_val > 0.3: # 中性
                text = f"請問有關於{random.choice(actions)}的消息嗎？"
                label = 3
            else: # 低禮貌
                text = f"{random.choice(rude_headers)}，{random.choice(actions)}給我"
                label = 1
            data.append([text, target_type, label])
        
        df = pd.DataFrame(data, columns=['text', 'target', 'label'])
        df.to_csv(filename, index=False, encoding='utf-8-sig')

generate_corpus_if_not_exists()

# --- 2. 載入 NLP 模型與語料庫 ---
@st.cache_resource
def load_nlp():
    try:
        return spacy.load("zh_core_web_sm")
    except:
        return None

@st.cache_data
def load_corpus():
    return pd.read_csv('campus_corpus.csv')

nlp = load_nlp()
corpus_df = load_corpus()

# --- 3. 禮貌診斷邏輯 ---
def diagnose_politeness(user_input):
    base_score = 3.0
    for _, row in corpus_df.iterrows():
        if str(row['text'])[:4] in user_input:
            base_score = float(row['label'])
            break
            
    bonus = 0
    if nlp:
        doc = nlp(user_input)
        polite_keywords = ["請", "您", "請問","麻煩", "感謝", "謝謝", "不好意思", "抱歉", "打擾", "教安", "順心"]
        rude_keywords = ["欸", "喂", "誒", "喔", "蛤  ", "快點", "給我", "直接", "白痴", "智障", "靠北", "靠北", "誒幹", "欸幹", "幹"]
        for token in doc:
            if token.text in polite_keywords: bonus += 0.5
            if token.text in rude_keywords: bonus -= 1.0
                
    return max(1.0, min(5.0, base_score + bonus))

# --- 4. 網頁介面配置 ---
st.set_page_config(page_title="大學生存指南", page_icon="🪄")
st.title("🪄 說話的藝術 —— 大學生存指南")
st.subheader("高情商社交魔法師：AI 診斷 x 精準語境適配系統")

# --- 部份 A: AI 語意診斷區 ---
st.write("### 🤖 第一階段：AI 語意診斷")
st.caption("輸入你的原始草稿，讓我們分析其中的禮貌程度。")
user_raw_input = st.text_area("請輸入原始訊息：", placeholder="例如：預報給我參考", key="diag_input")

if st.button("開始 AI 診斷"):
    if user_raw_input:
        score = diagnose_politeness(user_raw_input)
        percent = (score / 5.0) * 100
        st.metric("禮貌數值 (Politeness)", f"{score:.1f} / 5.0", delta=f"{percent:.1f}%")
        st.progress(score / 5.0)
        
        if score <= 2.5:
            st.error("❌ 診斷結果：語氣可能過於直白，容易造成社交衝突。")
        elif score <= 3.9:
            st.info("ℹ️ 診斷結果：語氣中規中矩，但建議參考下方模版進行美化。")
        else:
            st.success("✅ 診斷結果：非常有禮貌！請繼續保持。")
    else:
        st.warning("請先輸入文字內容。")

st.divider()

# --- 部份 B: 原始 chat_art.py 模版區 (完全保留邏輯) ---
st.write("### 🎭 第二階段：高情商模版轉換")

# Step 0: 姓名輸入
user_name = st.text_input("**Step 0: 請輸入您的姓名**", placeholder="例如：王小明")

col_a, col_b = st.columns(2)
with col_a:
    target = st.radio("**Step 1: 溝通對象**", ["教授", "學長姐", "平輩 (不熟)"], horizontal=True)
with col_b:
    scenario = st.selectbox("**Step 2: 溝通情境**", ["找人索取或借東西", "請假申請", "寄信 (加簽/通用)", "委婉拒絕他人"])

if not user_name:
    st.warning("⚠️ 請先輸入姓名以生成完整內容。")

st.divider()
st.write(f"#### 📝 針對【{target}】的模版預覽")

# --- 原始情境邏輯 ---

# 情境 1: 找人索取或借東西
if scenario == "找人索取或借東西":
    col1, col2 = st.columns(2)
    with col1: item = st.text_input("想借的東西", placeholder="例如：實驗預報")
    with col2: other_name = st.text_input("對方稱呼", placeholder="例如：王學長")
    
    if st.button("生成索取模版"):
        if target == "教授":
            res = f"{other_name}您好，我是學生 {user_name}。不好意思打擾老師，想請問老師是否方便提供「{item}」供學生參考學習？若不便提供也沒關係，感謝老師指導。"
        elif target == "學長姐":
            res = f"{other_name}你好，我是 {user_name}。打擾了，想請問你手邊是否還有「{item}」方便借我參考呢？因為最近在準備相關內容，希望能向你請教，非常感謝你的幫忙！"
        else:
            res = f"{other_name}同學你好，不好意思打擾了，我是 {user_name}。想請問你手邊是否有「{item}」方便借我參考一下呢？謝謝你！"
        st.code(res)

# 情境 2: 請假申請
elif scenario == "請假申請":
    col1, col2 = st.columns(2)
    with col1: leave_time = st.text_input("請假時間")
    with col2: reason = st.text_input("請假理由")
    
    if st.button("生成請假模版"):
        if target == "教授":
            res = f"教授您好，我是學生 {user_name}。因「{reason}」之故，需向您請假「{leave_time}」的課程。進度我會再補齊，特此報備，謝謝教授。"
        elif target == "學長姐":
            res = f"{target}你好，我是 {user_name}。因為我「{reason}」，所以「{leave_time}」的討論沒辦法參加，真的抱歉，後續我會跟上，謝謝！"
        else:
            res = f"你好，我是 {user_name}。我「{leave_time}」因為「{reason}」的關係沒辦法過去了，進度再麻煩你們，我會再補上，謝謝！"
        st.code(res)

# 情境 3: 寄信 (加簽/通用)
elif scenario == "寄信 (加簽/通用)":
    if target == "教授":
        dept = st.text_input("使用者系級", placeholder="例如：生科系大一")
        sid = st.text_input("學號", placeholder="例如：4114052000")
        mail_type = st.segmented_control("選擇信件類型", ["課程加簽", "通用格式"])
        
        if mail_type == "課程加簽":
            course = st.text_input("想加簽的課程名稱")
            if st.button("生成加簽信"):
                res = f"""教授您好：
我是 {dept} {user_name}（學號：{sid}）。
想請教老師是否能加簽您本學期所開設的「{course}」課程。
原先因衝堂關係沒有在初選時及時選課，我也已向其餘同學詢問過教授的授課規定，希望教授能同意加簽。
下週我會到課堂上詢問教授意願，感謝您惠予學生學習機會。

敬祝 順心

學生 {user_name} 敬上
{date.today()}"""
                st.code(res, language="")
        elif mail_type == "通用格式":
            reason_short = st.text_input("來信緣由", placeholder="例如：課程加簽、退選、請假")
            if st.button("生成通用信"):
                res = f"""教授好：
我是 {dept} {user_name}（學號：{sid}）。

此信是想詢問有關課程的「{reason_short}」相關事宜。
【請在此處自行補上詳細的來龍去脈，例如：目前選課遇到的狀況或請假的具體時間】

以上訊息，謝謝教授查閱，再麻煩教授撥冗回覆。

敬祝 順心

{dept} {user_name} 敬上"""
                st.code(res, language="")
                st.warning("💡 提示：請記得在括號處補充說明喔！")
    else:
        st.warning(f"💡 寄信功能主要針對『教授』設計。面對『{target}』建議使用通訊軟體，請參考其他情境。")

# --- 情境 4: 委婉拒絕他人 ---
elif scenario == "委婉拒絕他人":
    refuse_reason = st.selectbox(
        "選擇拒絕理由：",
        ["家裡有事", "已經有約了", "正在趕作業/報告", "身體不太舒服"]
    )
    
    if st.button("生成拒絕模版"):
        if target == "教授":
            templates = {
                "家裡有事": "教授您好，感謝您的邀請。當天因家中已有重要行程安排，不克前往，深感抱歉，預祝活動順利進行。",
                "已經有約了": "老師您好，很遺憾該時段我已有既定行程，無法參與本次討論，謝謝老師的邀約。",
                "正在趕作業/報告": "教授您好，近期因課業負荷較重，需專注於報告撰寫，恐無法分身參與，還請老師見諒。",
                "身體不太舒服": "老師您好，這兩天身體狀況欠佳，需在家休養，無法參與課程活動，特此向老師說明。"
            }
        elif target == "學長姐":
            templates = {
                "家裡有事": "學長姐不好意思，那天家裡剛好有事要處理，恐怕沒辦法過去了，謝謝你們的邀約！",
                "已經有約了": "謝謝學長姐的邀請，但我那天已經先有約了，這次就先不參加了，祝你們玩得開心！",
                "正在趕作業/報告": "不好意思，我最近那個報告快來不及完成了，這幾天必須閉關趕工，下次有機會一定參加！",
                "身體不太舒服": "不好意思，我今天感覺身體有點不太舒服，想先休息一下，這次就先不過去了，祝活動順利。"
            }
        else:
            templates = {
                "家裡有事": "不好意思，那天我剛好家裡有點事要處理，這次就沒辦法參加了，謝謝你！",
                "已經有約了": "真不湊巧，我那天已經先跟別人約好了，這次就不過去了，下次有機會再說！",
                "正在趕作業/報告": "不好意思，我作業真的快寫不完了，這幾天可能都要趕著完成，這次沒辦法參加。",
                "身體不太舒服": "抱歉，我今天身體不太舒服，想說休息一下，這次就先不過去了，謝謝你的邀請！"
            }
        st.code(templates[refuse_reason], language="")

st.divider()
st.caption("© 2026 大學生存指南開發小組 - 讓校園生活更優雅")