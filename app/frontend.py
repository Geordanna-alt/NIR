import os

import httpx
import streamlit as st

st.set_page_config(page_title="NIR — Генерация РПД", layout="wide")

API_URL = os.environ.get("API_URL", "http://localhost:8000/api/v1")

st.title("Генератор рабочей программы дисциплины (РПД)")
st.markdown("Заполните параметры дисциплины для генерации полного пакета документов.")

with st.sidebar:
    st.header("Параметры генерации")
    discipline = st.text_input("Название дисциплины", "Машинное обучение")
    specialization = st.text_input("Код специальности", "09.03.01")
    institute = st.text_input("Институт", "ИИТ")
    department = st.text_input("Кафедра", "ВТ")
    total = st.number_input("Всего часов", 16, 1000, 144)
    lecture = st.number_input("Лекции (часов)", 0, 500, 32)
    practice = st.number_input("Практики (часов)", 0, 500, 32)
    lab = st.number_input("Лабораторные (часов)", 0, 500, 16)

    generate_btn = st.button("Сгенерировать", type="primary", use_container_width=True)

    st.divider()
    st.subheader("Метрики LLM")
    metrics_btn = st.button("Обновить метрики", use_container_width=True)


tab1, tab2 = st.tabs(["Результат", "Метрики"])

with tab2:
    if metrics_btn:
        with st.spinner("Загрузка метрик..."):
            try:
                resp = httpx.get(f"{API_URL}/metrics", timeout=5)
                m = resp.json()["metrics"]
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Всего вызовов", m["total_calls"])
                col2.metric("Успешно", m["successful"])
                col3.metric("Средняя задержка", f"{m['avg_latency_ms']}ms")
                col4.metric("Всего токенов", m["total_tokens"])

                records_resp = httpx.get(f"{API_URL}/metrics/records", timeout=5)
                records = records_resp.json()["records"]
                if records:
                    st.dataframe(
                        [
                            {
                                "Провайдер": r["provider"],
                                "Модель": r["model"],
                                "Токенов (вход)": r["prompt_tokens"],
                                "Токенов (выход)": r["completion_tokens"],
                                "Задержка (ms)": r["latency_ms"],
                                "Успех": "✅" if r["success"] else "❌",
                                "Ошибка": r["error"] or "",
                            }
                            for r in reversed(records)
                        ],
                        use_container_width=True,
                    )
            except Exception as e:
                st.error(f"Ошибка получения метрик: {e}")
    else:
        st.info("Нажмите 'Обновить метрики' для просмотра.")

with tab1:
    if generate_btn:
        with st.spinner("Генерация... Это может занять несколько минут."):
            payload = {
                "discipline_name": discipline,
                "specialization": specialization,
                "institute": institute,
                "department": department,
                "total_hours": total,
                "lecture_hours": lecture,
                "practice_hours": practice,
                "lab_hours": lab,
            }
            try:
                resp = httpx.post(f"{API_URL}/generate/full", json=payload, timeout=600)
                data = resp.json()
                if data.get("status") == "error":
                    st.error(f"Ошибка: {data.get('error', 'неизвестная ошибка')}")
                elif data.get("status") == "completed":
                    result = data.get("result", {})
                    st.success("Генерация завершена!")

                    doc_col1, doc_col2 = st.columns(2)
                    with doc_col1:
                        if result.get("rpd"):
                            with st.expander("Рабочая программа дисциплины", expanded=True):
                                st.json(result["rpd"])
                        if result.get("passport"):
                            with st.expander("Паспорт программы"):
                                st.json(result["passport"])
                        if result.get("normative_context"):
                            with st.expander("Нормативный контекст (ФГОС)"):
                                st.json(result["normative_context"])
                    with doc_col2:
                        if result.get("methods"):
                            with st.expander("Методические материалы"):
                                st.json(result["methods"])
                        if result.get("lecture"):
                            with st.expander("Лекционный курс"):
                                st.json(result["lecture"])
                        if result.get("practice"):
                            with st.expander("Практические задания"):
                                st.json(result["practice"])

                    errors = result.get("errors", [])
                    if errors:
                        st.warning(f"Были ошибки: {'; '.join(errors)}")
                else:
                    st.info(f"Статус: {data.get('status')}")
            except Exception as e:
                st.error(f"Ошибка запроса: {e}")
    else:
        st.info("Заполните параметры в боковой панели и нажмите 'Сгенерировать'.")
