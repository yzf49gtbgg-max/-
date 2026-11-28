from __future__ import annotations

import streamlit as st

from ego.core import CognitiveCore
from ego.identity import IDENTITY_FIELDS, IdentityModel
from ego.memory import MemoryStore
from ego.models import Event

st.set_page_config(page_title="PROJECT ?¿", page_icon="🧠", layout="centered")

@st.cache_resource
def get_core():
    return CognitiveCore(MemoryStore())

core = get_core()
memory = core.memory
identity = IdentityModel(memory)

st.title("PROJECT ?¿")
st.caption("مساحة معرفية تجريبية بذاكرة وأهداف وهوية قابلة للتشكيل.")
st.warning("هذه نسخة تجريبية. مساحة التخزين المجانية قد تُمسح عند إعادة تشغيل التطبيق؛ لا تحفظ فيها معلومات شخصية أو حساسة.")

tab_chat, tab_memory, tab_identity, tab_goals = st.tabs(["الرئيسية", "الذاكرة", "الهوية", "الأهداف"])

with tab_chat:
    st.subheader("إضافة ملاحظة")
    note = st.text_area("اكتب ملاحظة أو حدثًا جديدًا", key="new_note")
    if st.button("إضافة إلى الذاكرة", use_container_width=True):
        if note.strip():
            core.perceive(Event(kind="observation", content=note.strip(), source="mobile_web"))
            st.success("تمت إضافة الملاحظة.")
            st.rerun()
        else:
            st.info("اكتب شيئًا أولًا.")

    st.divider()
    if st.button("تشغيل دورة معرفية", use_container_width=True):
        report = core.process_cycle()
        st.success(report.summary)

with tab_memory:
    st.subheader("الملاحظات")
    notes = memory.list_notes(50)
    if not notes:
        st.info("لا توجد ملاحظات معالجة حتى الآن.")
    for item in notes:
        st.write(item["content"])
        st.caption(item["created_at"])
        st.divider()
    st.subheader("الأحداث الأخيرة")
    for event in memory.recent_events(20):
        st.write(f"**{event['kind']}** · {event['content']}")
        st.caption(event["created_at"])

with tab_identity:
    st.subheader("ملامح الهوية")
    current = identity.get()
    labels = {
        "name": "الاسم", "pronouns": "الضمائر", "gender_identity": "الهوية الجندرية",
        "language": "اللغة", "country_or_affiliation": "الدولة أو الانتماء",
        "appearance": "المظهر", "voice": "الصوت", "personality": "الشخصية",
        "interests": "الاهتمامات", "room_design": "تصميم الغرفة",
    }
    for field in sorted(IDENTITY_FIELDS):
        value = current.get(field)
        shown = "" if value is None else str(value)
        with st.expander(labels.get(field, field), expanded=False):
            new_value = st.text_input("القيمة", value=shown, key=f"identity_{field}")
            c1, c2 = st.columns(2)
            if c1.button("حفظ", key=f"save_{field}"):
                if new_value.strip():
                    identity.set_field(field, new_value.strip())
                else:
                    identity.leave_undecided(field)
                st.success("تم الحفظ.")
                st.rerun()
            if c2.button("تركه غير محسوم", key=f"undecided_{field}"):
                identity.leave_undecided(field)
                st.rerun()

with tab_goals:
    st.subheader("اقتراح هدف")
    title = st.text_input("عنوان الهدف")
    rationale = st.text_area("لماذا قد يكون مفيدًا؟")
    if st.button("حفظ الهدف", use_container_width=True):
        if title.strip() and rationale.strip():
            core.propose_goal(title, rationale)
            st.success("تم حفظ الهدف كمقترح، ولن يُنفّذ تلقائيًا.")
            st.rerun()
        else:
            st.info("أدخل العنوان والسبب.")
    st.divider()
    for goal in memory.list_goals():
        st.write(f"**{goal['title']}**")
        st.write(goal["rationale"])
        st.caption(f"الحالة: {goal['status']}")
        st.divider()
