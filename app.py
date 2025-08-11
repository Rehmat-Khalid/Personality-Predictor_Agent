"""
Personality Prediction — Premium Streamlit app
Bilingual: English <-> Roman Urdu
Ready to run: `streamlit run app.py`
"""

import streamlit as st
from datetime import date, datetime

# ---------- Page config ----------
st.set_page_config(
    page_title="Personality Prediction — Rehmat Khalid",
    page_icon="🪄",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ---------- Styling (modern dark professional with animated buttons) ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');

    html, body, .stApp {
        background-color: #000000;
        color: #E6F0FF;
        font-family: 'Inter', sans-serif;
        line-height:1.45;
    }
    .main-card {
        background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(139,92,246,0.02));
        padding: 20px;
        border-radius: 16px;
        box-shadow: 0 10px 30px rgba(2,6,23,0.6);
        border: 1px solid rgba(255,255,255,0.03);
    }
    .title { font-size:20px; font-weight:800; color:#FFD966; }
    .subtitle { color:#9FB3D6; margin-top:4px; margin-bottom:8px; }
    .muted { color:#91A7C0; font-size:13px; }
    .chip { display:inline-block; padding:6px 10px; border-radius:999px; background: rgba(255, 217, 102, 0.06); color:#FFD966; font-weight:700; }
    .section-title { color:#CFE4FF; font-weight:700; margin-bottom:6px; }
    .result { background: rgba(255,255,255,0.01); padding:14px; border-radius:12px; border:1px solid rgba(255,255,255,0.02); }
    .small { font-size:13px; color:#cbd9f2; }
    footer { color:#7f8ca3; font-size:12px; text-align:center; margin-top:14px; }

    /* Animated gradient button styles */
    .stButton > button {
        background: linear-gradient(270deg, #ff6ec4, #7873f5, #4ade80, #facc15);
        background-size: 800% 800%;
        animation: gradientShift 6s ease infinite;
        color: white !important;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1.2rem;
        font-weight: bold;
        font-size: 16px;
        cursor: pointer;
        box-shadow: 0px 4px 15px rgba(0,0,0,0.4);
        transition: transform 0.2s ease-in-out;
    }
    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0px 6px 20px rgba(0,0,0,0.5);
    }
    @keyframes gradientShift {
        0% {background-position: 0% 50%;}
        50% {background-position: 100% 50%;}
        100% {background-position: 0% 50%;}
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Data helpers ----------
ZODIAC = [
    ("Capricorn ♑",  (12,22), (1,19), "Brown", "Dates", "Garnet", 8),
    ("Aquarius ♒",   (1,20),  (2,18),  "Blue", "Nuts", "Amethyst", 4),
    ("Pisces ♓",     (2,19),  (3,20),  "Sea Green", "Fish", "Aquamarine", 3),
    ("Aries ♈",      (3,21),  (4,19),  "Red", "Spicy Food", "Diamond", 9),
    ("Taurus ♉",     (4,20),  (5,20),  "Green", "Chocolate", "Emerald", 6),
    ("Gemini ♊",     (5,21),  (6,20),  "Yellow", "Sandwich", "Agate", 5),
    ("Cancer ♋",     (6,21),  (7,22),  "White", "Biryani", "Pearl", 2),
    ("Leo ♌",        (7,23),  (8,22),  "Gold", "BBQ", "Ruby", 1),
    ("Virgo ♍",      (8,23),  (9,22),  "Navy", "Salad", "Sapphire", 7),
    ("Libra ♎",      (9,23),  (10,22), "Pink", "Pasta", "Opal", 6),
    ("Scorpio ♏",    (10,23), (11,21), "Maroon", "Chocolate", "Topaz", 5),
    ("Sagittarius ♐",(11,22), (12,21), "Purple", "Biryani", "Turquoise", 3),
]
DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
COLOR_MAP = {1:"Blue",2:"Green",3:"Yellow",4:"Red",5:"Purple",6:"Orange",7:"Teal",8:"Black",9:"Gold"}

def zodiac_by_date(dob):
    m, d = dob.month, dob.day
    for sign, (sm, sd), (em, ed), color, food, stone, num in ZODIAC:
        if (sm < em) or (sm == em and sd <= ed):
            if (m, d) >= (sm, sd) and (m, d) <= (em, ed):
                return {"sign": sign, "color": color, "food": food, "stone": stone, "number": num}
        else:
            if (m, d) >= (sm, sd) or (m, d) <= (em, ed):
                return {"sign": sign, "color": color, "food": food, "stone": stone, "number": num}
    return {"sign":"Capricorn ♑", "color":"Brown", "food":"Dates","stone":"Garnet","number":8}

def reduce_to_digit(n):
    while n > 9:
        n = sum(int(ch) for ch in str(n))
    return n

def lucky_number_from_dob(dob):
    total = sum(int(ch) for ch in f"{dob.year}{dob.month:02d}{dob.day:02d}")
    return reduce_to_digit(total)

def lucky_day_from_number(n): return DAYS[(n-1) % 7]
def age_from_dob(dob):
    today = date.today()
    years = today.year - dob.year
    if (today.month, today.day) < (dob.month, dob.day):
        years -= 1
    return years

def estimate_personality(fav_food, hobby, motto, zodiac):
    text = " ".join([str(fav_food), str(hobby), str(motto), zodiac.get("sign", "")]).lower()
    scores = {"E":0,"I":0,"S":0,"N":0,"T":0,"F":0,"J":0,"P":0}

    if any(tok in text for tok in ["party","friends","social","talk","meet","bbq","adventur","travel","people","public"]): scores["E"] += 2
    if any(tok in text for tok in ["alone","quiet","read","study","soch","akela","ghar"]): scores["I"] += 2
    if any(tok in text for tok in ["detail","practical","organize","plan","kitab","skill","routine","hands-on","task","work","study"]): scores["S"] += 2
    if any(tok in text for tok in ["imagine","dream","creative","vision","idea","soch","khayal","future"]): scores["N"] += 2
    if any(tok in text for tok in ["logic","analyze","math","code","solve","problem","strategy","tech","engineer","compute"]): scores["T"] += 2
    if any(tok in text for tok in ["care","feel","help","people","empath","dost","family","relation"]): scores["F"] += 2
    if any(tok in text for tok in ["schedule","plan","organized","discipline","deadline","focused","routine","goal"]): scores["J"] += 2
    if any(tok in text for tok in ["flexible","spontan","curious","adapt","explore","procrastin"]): scores["P"] += 2

    e_i = "E" if scores["E"] >= scores["I"] else "I"
    s_n = "S" if scores["S"] >= scores["N"] else "N"
    t_f = "T" if scores["T"] >= scores["F"] else "F"
    j_p = "J" if scores["J"] >= scores["P"] else "P"
    mbti = f"{e_i}{s_n}{t_f}{j_p}"

    desc_map = {
        "E": "Outgoing & people-oriented","I": "Reserved & reflective",
        "S": "Detail-focused & practical","N": "Big-picture & imaginative",
        "T": "Analytical & objective","F": "Empathetic & values-driven",
        "J": "Organized & decisive","P": "Flexible & spontaneous"
    }
    short_desc = f"{desc_map[e_i]}, {desc_map[s_n]}, {desc_map[t_f]}, {desc_map[j_p]}."

    strengths = ["Great communicator","Good in teams"] if e_i == "E" else ["Deep thinker","Focused independently"]
    weaknesses = ["May overcommit socially"] if e_i == "E" else ["May appear distant initially"]
    strengths += ["Practical & reliable"] if s_n == "S" else ["Creative & visionary"]
    weaknesses += ["May resist big changes"] if s_n == "S" else ["May skip details"]
    strengths += ["Clear logical decisions"] if t_f == "T" else ["High interpersonal skills"]
    weaknesses += ["May seem blunt"] if t_f == "T" else ["May avoid tough decisions"]
    strengths += ["Disciplined & goal-driven"] if j_p == "J" else ["Adaptable & curious"]
    weaknesses += ["May be rigid"] if j_p == "J" else ["May procrastinate"]

    careers = ["Technical roles (engineering, ops, implementation)"] if s_n == "S" else ["Creative & strategy roles (design, research, planning)"]
    careers += ["Analysis-heavy: data, coding, finance"] if t_f == "T" else ["People-focused: HR, product, counselling"]

    return {"mbti": mbti, "short_desc": short_desc, "strengths": strengths[:6], "weaknesses": weaknesses[:6], "careers": careers}

def build_plain_report(lang, header, meta, extra, inputs, persona):
    fav_food, hobby, thinking = inputs
    if lang == "English":
        lines = [header, meta, extra, "", "Inputs:", f" - Favourite Food: {fav_food or '—'}",
                 f" - Hobby: {hobby or '—'}", f" - Thinking / : {thinking or '—'}", "",
                 f"Personality Type: {persona['mbti']}", f"Summary: {persona['short_desc']}", "",
                 "Strengths:"] + [f" - {s}" for s in persona["strengths"]] + ["", "Areas to Improve:"] + \
                 [f" - {w}" for w in persona["weaknesses"]] + ["", "Recommended Careers:"] + \
                 [f" - {c}" for c in persona["careers"]] + ["", "Advice: Nurture your strengths, rest well, and keep learning."]
    else:
        lines = [header, meta, extra, "", "Aap ki Details:", f" - Pasandida Khana: {fav_food or '—'}",
                 f" - Shauq: {hobby or '—'}", f" - Soch / Motto: {thinking or '—'}", "",
                 f"Shakhsi Type: {persona['mbti']}", f"Khulasah: {persona['short_desc']}", "",
                 "Khoobiyaan:"] + [f" - {s}" for s in persona["strengths"]] + ["", "Behtari ke Maydaan:"] + \
                 [f" - {w}" for w in persona["weaknesses"]] + ["", "Career ke Mashware:"] + \
                 [f" - {c}" for c in persona["careers"]] + ["", "Mashwara: Apni khoobiyaan barhao, aaraam karo, aur seekhte raho."]
    return "\n".join(lines)

def main():
    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.markdown('<div class="title">🪄 Personality Prediction — Premium Agent</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Professional • Deploy-ready • Bilingual (English / Roman Urdu)</div>', unsafe_allow_html=True)
    st.markdown('<div class="chip">By <strong>Rehmat Khalid</strong></div>', unsafe_allow_html=True)

    lang = st.radio("Language / Zuban:", ("English", "Roman Urdu"), horizontal=True)
    dob = st.date_input("📅 Date of Birth", min_value=date(1900,1,1), max_value=date.today(), value=date(2000,1,1))
    fav_food = st.text_input("🍽 Favourite food", value="")
    hobby = st.text_input("🎯 Hobby / Pasand", value="")
    thinking = st.text_area("💭 Your thinking ", value="", height=100)

    if st.button("🔮 Generate Report"):
        zodiac = zodiac_by_date(dob)
        lucky_num = lucky_number_from_dob(dob)
        lucky_day = lucky_day_from_number(lucky_num)
        lucky_color = COLOR_MAP.get(lucky_num, zodiac["color"])
        age = age_from_dob(dob)
        persona = estimate_personality(fav_food, hobby, thinking, zodiac)

        header = f"✨ Report — {dob.strftime('%b %d, %Y')} — Age: {age}" if lang == "English" else f"✨ Report — {dob.strftime('%d %b %Y')} — Umar: {age}"
        meta = f"Star Sign: {zodiac['sign']}  •  Lucky Number: {lucky_num}  •  Lucky Day: {lucky_day}"
        extra = f"Lucky Color: {lucky_color}  •  Lucky Food: {zodiac['food']}  •  Lucky Stone: {zodiac['stone']}"

        st.markdown('<div class="result">', unsafe_allow_html=True)
        st.write(header)
        st.write(meta)
        st.write(extra)
        st.info(f"Estimated Type: {persona['mbti']} — {persona['short_desc']}")
        st.write("**Strengths:**")
        for s in persona["strengths"]: st.write(f"• {s}")
        st.write("**Areas to improve:**")
        for w in persona["weaknesses"]: st.write(f"• {w}")
        st.write("**Career & Growth Tips:**")
        for c in persona["careers"]: st.write(f"• {c}")
        st.success("✨ Advice: Nurture your strengths, practice rest, and build skills that match your natural style.")
        st.markdown('</div>', unsafe_allow_html=True)

        report_text = build_plain_report(lang, header, meta, extra, (fav_food, hobby, thinking), persona)
        st.download_button("⬇️ Download Report", report_text, file_name="personality_report.txt")

    st.markdown("<footer>Made with ❤️ by <strong>Rehmat Khalid It Expert</strong></footer>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()


