import streamlit as st
import pandas as pd
from datetime import datetime
import os
import smtplib
from email.message import EmailMessage

LOGO_PATH = "logo.png"  # Your logo

# Email credentials from Streamlit secrets
EMAIL_FROM = st.secrets["EMAIL_FROM"]
EMAIL_PASSWORD = st.secrets["EMAIL_PASSWORD"]
EMAIL_TO = st.secrets["EMAIL_TO"]

# ======================
# Language & Texts
# ======================
LANGUAGES = {
    "English": {
        "APP_NAME": "CLEANSE-V2 Survey",
        "QUESTIONS": [
            ("Source of drinking water", ["Municipal Pipeline", "Tube well", "Bore well", "Public well", "Tanker supply", "Hand Pump", "Open well"]),
            ("Source of water used for other household activities (washing, bathing, cleaning, recreation)", ["Lake water", "Municipal pipeline", "Own pond", "Bore well", "Tube well", "Public well", "Tanker supply", "Hand Pump"]),
            ("Mode of water treatment before consumption", ["Boiling", "Filtering", "Chlorination"]),
            ("Do you experience shortage in the supply of drinking water?", ["Regular supply", "Irregular supply", "Supply stops when there is heavy rain or floods", "Reduced supply in summer"]),
            ("Do you use disinfectant in the toilet?", ["Regularly", "Less frequently", "Never"]),
            ("Does anyone in your house practice open defaecation?", ["Children <10 years", "Old people >60 years", "People of all age groups", "None"]),
            ("In case of open defaecation, how far from any water source?", ["Close to the well/ lake/ river/ sea", "Far from the well/ lake/ river/ sea"]),
            ("Frequency of open defaecation?", ["Regularly", "Only when toilets are flooded", "Never"]),
            ("Does your septic tank or compound get flooded?", ["During rainy season", "When it is full", "Only during floods", "Regularly during high/spring tides", "Never"]),
            ("Distance between your septic tank and drinking water source", ["<5 meter", "5-10 meter", ">10 meters"]),
            ("Incidence of Cholera/ADD/ water borne diseases", ["Monthly", "Yearly", "Rarely"]),
            ("Age group highly affected by above symptoms", ["Children (0-10 years)", "Adolescents (11-18 years)", "Adult males (19-60 years)", "Adult females (19-60 years)", "Old people (>60 years)"]),
            ("Relation of these cases with a break/leaking in sewage/water pipes", ["Yes", "No"]),
            ("Do you have tullu pump installed in your house?", ["Yes", "No"]),
            ("Is there any water logging near your house?", ["Yes", "No"]),
            ("What kind of sewage system do you have?", ["Open Nalla (Open Drain)", "Municipal Co-operation sewage system", "Covered Nalla (Drain)"]),
            ("Where do you dispose your waste?", ["Municipal co-operation come to collect", "Dump in a nearby open place", "Throw randomly anywhere"]),
            ("Color of water", ["Muddy Brown", "Colorless"]),
            ("Bad smell of water", ["Yes", "No"])
        ],
        "METADATA": {"Survey Number": "Survey Number", "Date": "Date", "Location": "Location (lat, lon or address)"},
        "BUTTONS": {"start": "Start Survey", "prev": "Previous", "next": "Next", "submit": "Submit Survey"},
        "SUCCESS_MSG": "Survey CSV sent to"
    },
    "हिन्दी": {
        "APP_NAME": "CLEANSE-V2 सर्वेक्षण",
        "QUESTIONS": [
            ("पीने के पानी का स्रोत", ["नगर निगम पाइपलाइन", "टयूब वैल", "बोर वैल", "सार्वजनिक कुआं", "टैंकर सप्लाई", "हैड पंप", "खुला कुँआं"]),
            ("अन्य घरेलू गतिविधियों (धोने, स्नान, सफाई, मनोरंजन) के लिए उपयोग किए जाने वाले पानी का स्रोत", ["झील का पानी", "नगरपालिका पाइपलाइन", "अपना तालाब", "बोर वैल", "टयूब वैल", "सार्वजनिक कुआं", "टैंकर सप्लाई", "हैड पंप"]),
            ("उपभोग से पहले जल उपचार की विधि", ["उबलना", "छानना", "क्लोरीनेशन"]),
            ("क्या आप पीने के पानी की आपूर्ति में कमी का अनुभव करते हैं?", ["नियमित आपूर्ति", "अनियमित आपूर्ति", "भारी बारिश या बाढ़ आने पर सप्लाई बंद हो जाती है", "गर्मियों में सप्लाई कम हो गई"]),
            ("क्या आप शौचालय में कीटाणुनाशक का उपयोग करते हैं?", ["नियमित रूप से", "कभी कभी", "कभी नहीं"]),
            ("क्या आपके घर में कोई खुले में शौच करता है?", ["बच्चे <10 वर्ष", "वृद्ध लोग >60 वर्ष", "सभी आयु वर्ग के लोग", "कोई नहीं"]),
            ("खुले में शौच के मामले में, आप किसी जल स्रोत से कितनी दूर खुले में शौच करते हैं?", ["कुएं/झील/नदी/ तालाब के करीब", "कुएं/झील/नदी/ तालाब से दूर"]),
            ("खुले में शौच की आवृत्ति?", ["नियमित रूप से", "केवल तभी जब शौचालयों में पानी भर जाए", "कभी नहीं"]),
            ("क्या आपके सेप्टिक टैंक या परिसर में पानी भर जाता है?", ["बरसात के मौसम में", "जब यह भर जाए", "केवल बाढ़ के दौरान", "नियमित रूप से उच्च/पूर्णिमा की ज्वार के दौरान", "कभी नहीं"]),
            ("आपके सेप्टिक टैंक और पेयजल स्रोत के बीच की दूरी", ["<5 मीटर", "5-10 मीटर", ">10 मीटर"]),
            ("निम्नलिखित लक्षणों में से किसी एक के साथ हैजा/एडीडी/जल जनित रोगों की घटना", ["हर महीने", "सालाना", "कभी कभी"]),
            ("उपर्युक्त लक्षणों से कौन सा आयु वर्ग अत्यधिक प्रभावित होता है", ["बच्चे (0-10 वर्ष)", "किशोर (11-18 वर्ष)", "वयस्क पुरुष (19-60 वर्ष)", "वयस्क महिलाएं (19-60 वर्ष)", "वृद्ध लोग (>60 वर्ष)"]),
            ("क्या यह उल्टी दस्त बुखार के मामले सीवेज पानी की पाइपलाइन के टूटने या रिसने के साथ संबंधित है", ["हाँ", "नहीं"]),
            ("आपके पास में क्या टुल्लू पंप है?", ["हाँ", "नहीं"]),
            ("क्या आपके घर के पास जलजमाव है?", ["हाँ", "नहीं"]),
            ("आपके पास किस प्रकार की सीवेज प्रणाली है?", ["खुला नाला", "नगर निगम सीवेज सिस्टम", "ढका हुआ नाला (नाली)"]),
            ("आप अपना कचरा कहां निपटाते हैं?", ["नगर निगम कुडे को लेने आता हैं", "पास में ही फेंक देते हैं", "बेतरतीब ढंग से कहीं भी फेंक देते हैं"]),
            ("पानी का रंग", ["साफ", "गंदला"]),
            ("पानी में दुर्गंध", ["हाँ", "नहीं"])
        ],
        "METADATA": {"सर्वेक्षण संख्या": "सर्वेक्षण संख्या", "तारीख": "तारीख", "स्थान": "स्थान (lat, lon या पता)"},
        "BUTTONS": {"start": "सर्वेक्षण प्रारंभ करें", "prev": "पिछला", "next": "अगला", "submit": "सर्वेक्षण सबमिट करें"},
        "SUCCESS_MSG": "सर्वेक्षण CSV भेज दिया गया"
    },
    "ਪੰਜਾਬੀ": {
        "APP_NAME": "CLEANSE-V2 ਸਰਵੇਖਣ",
        "QUESTIONS": [
            ("ਪੀਣ ਵਾਲੇ ਪਾਣੀ ਦਾ ਸਰੋਤ", ["ਮਿਊਂਸਪਲ ਪਾਈਪਲਾਈਨ", "ਟੀਬ ਵੈਲ", "ਬੋਰ ਖੂਹ", "ਜਨਤਕ ਖੂਹ", "ਟੈਂਕਰ ਦੀ ਸਪਲਾਈ", "ਟੁੱਲੂ ਪੰਪ", "ਖੁੱਲਾ ਖੂਹ"]),
            ("ਹੋਰ ਘਰੇਲੂ ਗਤੀਵਿਧੀਆਂ (ਧੋਣ, ਨਹਾਉਣ, ਸਫਾਈ, ਮਨੋਰੰਜਨ) ਲਈ ਵਰਤੇ ਜਾਣ ਵਾਲੇ ਪਾਣੀ ਦਾ ਸਰੋਤ", ["ਝੀਲ ਦਾ ਪਾਣੀ", "ਮਿਊਂਸਪਲ ਪਾਈਪਲਾਈਨ", "ਆਪਣਾ ਤਾਲਾਬ", "ਬੋਰ ਖੂਹ", "ਟੀਬ ਵੈਲ", "ਜਨਤਕ ਖੂਹ", "ਟੈਂਕਰ ਦੀ ਸਪਲਾਈ", "ਟੁੱਲੂ ਪੰਪ"]),
            ("ਖਪਤ ਤੋਂ ਪਹਿਲਾਂ ਪਾਣੀ ਦੇ ਇਲਾਜ ਦਾ ਢੰਗ", ["ਉਬਾਲਣਾ", "ਫਿਲਟਰਿੰਗ", "ਕਲੋਰੀਨੇਸ਼ਨ"]),
            ("ਕੀ ਤੁਹਾਨੂੰ ਪੀਣ ਵਾਲੇ ਪਾਣੀ ਦੀ ਸਪਲਾਈ ਵਿੱਚ ਕਮੀ ਮਹਿਸੂਸ ਹੁੰਦੀ ਹੈ?", ["ਨਿਯਮਤ ਸਪਲਾਈ", "ਅਨਿਯਮਿਤ ਸਪਲਾਈ", "ਭਾਰੀ ਮੀਂਹ ਜਾਂ ਹੜ੍ਹ ਆਉਣ 'ਤੇ ਸਪਲਾਈ ਬੰਦ ਹੋ ਜਾਂਦੀ ਹੈ", "ਗਰਮੀਆਂ ਵਿੱਚ ਸਪਲਾਈ ਘਟ ਜਾਂਦੀ ਹੈ"]),
            ("ਕੀ ਤੁਸੀਂ ਟਾਇਲਟ ਵਿੱਚ ਕੀਟਾਣੂਨਾਸ਼ਕ ਦੀ ਵਰਤੋਂ ਕਰਦੇ ਹੋ?", ["ਨਿਯਮਿਤ ਤੌਰ 'ਤੇ", "ਘੱਟ ਵਾਰ", "ਕਦੇ ਨਹੀਂ"]),
            ("ਕੀ ਤੁਹਾਡੇ ਘਰ ਵਿੱਚ ਕੋਈ ਖੁੱਲ੍ਹੇ ਵਿੱਚ ਸ਼ੌਚ ਦਾ ਅਭਿਆਸ ਕਰਦਾ ਹੈ?", ["10 ਸਾਲ ਤੋਂ ਘੱਟ ਬੱਚੇ", "ਬਜ਼ੁਰਗ ਲੋਕ> 60 ਸਾਲ", "ਹਰ ਉਮਰ ਵਰਗ ਦੇ ਲੋਕ", "ਕੋਈ ਨਹੀਂ"]),
            ("ਖੁੱਲੇ ਵਿੱਚ ਸ਼ੌਚ ਕਰਨ ਦੇ ਮਾਮਲੇ ਵਿੱਚ, ਤੁਸੀਂ ਕਿਸੇ ਵੀ ਪਾਣੀ ਦੇ ਸਰੋਤ ਤੋਂ ਕਿੰਨੀ ਦੂਰ ਖੁੱਲੇ ਵਿੱਚ ਸ਼ੌਚ ਦਾ ਅਭਿਆਸ ਕਰਦੇ ਹੋ?", ["ਖੂਹ/ਝੀਲ/ਨਦੀ/ਸਮੁੰਦਰ ਦੇ ਨੇੜੇ", "ਖੂਹ/ਝੀਲ/ਨਦੀ/ਸਮੁੰਦਰ ਤੋਂ ਦੂਰ"]),
            ("ਖੁੱਲ੍ਹੇ ਵਿੱਚ ਸ਼ੌਚ ਦੀ ਮਾਤਰਾ?", ["ਨਿਯਮਿਤ ਤੌਰ \"ਤੇ", "ਸਿਰਫ਼ ਉਦੋਂ ਜਦੋਂ ਪਖਾਨੇ ਭਰ ਜਾਂਦੇ ਹਨ", "ਕਦੇ ਨਹੀਂ"]),
            ("ਕੀ ਤੁਹਾਡਾ ਸੇਪਟਿਕ ਟੈਂਕ ਜਾਂ ਕੰਪਾਊਂਡ ਭਰ ਜਾਂਦਾ ਹੈ?", ["ਬਰਸਾਤ ਦੇ ਮੌਸਮ ਦੌਰਾਨ", "ਜਦੋਂ ਇਹ ਭਰ ਜਾਂਦਾ ਹੈ", "ਸਿਰਫ਼ ਹੜ੍ਹਾਂ ਦੌਰਾਨ", "ਉੱਚ/ਬਸੰਤ ਦੀਆਂ ਲਹਿਰਾਂ ਦੇ ਦੌਰਾਨ ਨਿਯਮਤ ਤੌਰ 'ਤੇ", "ਕਦੇ ਨਹੀਂ"]),
            ("ਤੁਹਾਡੇ ਸੇਪਟਿਕ ਟੈਂਕ ਅਤੇ ਪੀਣ ਵਾਲੇ ਪਾਣੀ ਦੇ ਸਰੋਤ ਵਿਚਕਾਰ ਦੂਰੀ", ["<5 ਮੀਟਰ", "5-10 ਮੀਟਰ", "> 10 ਮੀਟਰ"]),
            ("ਹੇਠ ਲਿਖੇ ਲੱਛਣਾਂ (ਉਲਟੀਆਂ, ਦਸਤ, ਬੁਖ਼ਾਰ) ਦੇ ਨਾਲ ਹੈਜ਼ਾ/ADD/ ਪਾਣੀ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਬਿਮਾਰੀਆਂ ਦੀਆਂ ਘਟਨਾਵਾਂ", ["ਮਹੀਨਾਵਾਰ", "ਸਾਲਾਨਾ", "ਘੱਟ ਹੀ"]),
            ("ਉਪਰੋਕਤ ਲੱਛਣਾਂ ਨਾਲ ਬਹੁਤ ਪ੍ਰਭਾਵਿਤ ਉਮਰ ਗਰੁੱਪ", ["ਬੱਚੇ (0-10 ਸਾਲ)", "ਜਵਾਨ (11-18 ਸਾਲ)", "ਬਾਲਗ ਪੁਰਸ਼ (19-60 ਸਾਲ)", "ਬਾਲਗ ਔਰਤਾਂ (19-60 ਸਾਲ)", "ਬਜ਼ੁਰਗ ਲੋਕ (60 ਸਾਲ ਤੋਂ ਵੱਧ)"]),
            ("ਇਨ੍ਹਾਂ ਮਾਮਲਿਆਂ ਦਾ ਸਬੰਧ ਲੈਟਰੀਨਾਂ, ਸੀਵਰੇਜ/ਪਾਣੀ ਦੀਆਂ ਪਾਈਪਾਂ ਵਿੱਚ ਟੁੱਟਣ/ਲੀਕ ਹੋਣ ਨਾਲ ਹੈ।", ["ਹਾਂ", "ਨਹੀਂ"]),
            ("ਕੀ ਤੁਹਾਡੇ ਘਰ ਵਿੱਚ ਟੁੱਲੂ ਪੰਪ ਲਗਾਇਆ ਹੋਇਆ ਹੈ?", ["ਹਾਂ", "ਨਹੀਂ"]),
            ("ਕੀ ਤੁਹਾਡੇ ਘਰ ਦੇ ਨੇੜੇ ਕੋਈ ਪਾਣੀ ਭਰਿਆ ਹੋਇਆ ਹੈ?", ["ਹਾਂ", "ਨਹੀਂ"]),
            ("ਤੁਾਡੇ ਕੋਲ ਕਿਸ ਤਰ੍ਹਾਂ ਦਾ ਸੀਵਰੇਜ ਸਿਸਟਮ ਹੈ?", ["ਖੁੱਲ੍ਹੀ ਨਾਲੀ", "ਮਿਊਂਸਪਲ ਕੋ-ਆਪਰੇਸ਼ਨ ਸੀਵਰੇਜ ਸਿਸਟਮ", "ਢੱਕੀ ਹੋਈ ਡਰੇਨ"]),
            ("ਤੁਸੀਂ ਆਪਣੇ ਕੂੜੇ ਦਾ ਨਿਪਟਾਰਾ ਕਿੱਥੇ ਕਰਦੇ ਹੋ?", ["ਨਗਰ ਨਿਗਮ ਦਾ ਸਹਿਯੋਗ ਇਕੱਠਾ ਕਰਦਾ ਹੈ", "ਨੇੜੇ ਦੀ ਖੁੱਲ੍ਹੀ ਥਾਂ 'ਤੇ", "ਕਿਸੇ ਵੀ ਥਾਂ 'ਤੇ"]),
            ("ਪਾਣੀ ਦਾ ਰੰਗ", ["ਚਿੱਕੜ ਵਾਲਾ ਭੂਰਾ", "ਬੇਰੰਗ"]),
            ("ਪਾਣੀ ਦੀ ਬੁਰੀ ਗੰਧ", ["ਹਾਂ", "ਨਹੀਂ"])
        ],
        "METADATA": {"ਸਰਵੇਖਣ ਨੰਬਰ": "ਸਰਵੇਖਣ ਨੰਬਰ", "ਤਾਰੀਖ": "ਤਾਰੀਖ", "ਸਥਾਨ": "ਸਥਾਨ (lat, lon ਜਾਂ ਪਤਾ)"},
        "BUTTONS": {"start": "ਸਰਵੇਖਣ ਸ਼ੁਰੂ ਕਰੋ", "prev": "ਪਿਛਲਾ", "next": "ਅਗਲਾ", "submit": "ਸਰਵੇਖਣ ਸਬਮਿਟ ਕਰੋ"},
        "SUCCESS_MSG": "ਸਰਵੇਖਣ CSV ਭੇਜ ਦਿੱਤਾ ਗਿਆ"
    }
}

# ======================
# Language selection
# ======================
language = st.selectbox("Select Language / भाषा चुनें / ਭਾਸ਼ਾ ਚੁਣੋ", list(LANGUAGES.keys()))
texts = LANGUAGES[language]

# ======================
# Session State Init
# ======================
if "page" not in st.session_state:
    st.session_state.page = 0
if "responses" not in st.session_state:
    st.session_state.responses = {}

# ======================
# Navigation & Submission
# ======================
def next_page():
    st.session_state.page += 1

def prev_page():
    st.session_state.page -= 1

def submit_survey():
    filename = "survey_results.csv"
    
    # Convert responses: join lists into strings
    clean_responses = {}
    for k, v in st.session_state.responses.items():
        if isinstance(v, list):
            clean_responses[k] = ", ".join(v)
        else:
            clean_responses[k] = v

    df = pd.DataFrame([clean_responses])
    
    if os.path.exists(filename):
        df.to_csv(filename, mode='a', index=False, header=False)
    else:
        df.to_csv(filename, index=False)

    try:
        msg = EmailMessage()
        subject = f"{texts['APP_NAME']} Submission ({st.session_state.responses.get(list(texts['METADATA'].keys())[0],'')})"
        msg['Subject'] = subject
        msg['From'] = EMAIL_FROM
        msg['To'] = EMAIL_TO
        msg.set_content("A new survey has been submitted. See attached CSV.")

        with open(filename, 'rb') as f:
            msg.add_attachment(f.read(), maintype='application', subtype='csv', filename=filename)

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(EMAIL_FROM, EMAIL_PASSWORD)
            smtp.send_message(msg)
        st.success(f"{texts['SUCCESS_MSG']} {EMAIL_TO}!")
    except Exception as e:
        st.error(f"Email sending failed: {e}")

    st.session_state.page = 0
    st.session_state.responses = {}

# ======================
# Build Pages
# ======================

# Page 0: Metadata
if st.session_state.page == 0:
    st.image(LOGO_PATH, width=150)
    st.title(texts['APP_NAME'])
    st.subheader("Survey Metadata" if language=="English" else "सर्वेक्षण मेटाडेटा" if language=="हिन्दी" else "ਸਰਵੇਖਣ ਮੈਟਾਡੇਟਾ")
    for key, label in texts['METADATA'].items():
        if "Date" in key or "ਤਾਰੀਖ" in key or "तारीख" in key:
            st.session_state.responses[key] = str(st.date_input(label, datetime.today()))
        else:
            st.session_state.responses[key] = st.text_input(label, value=st.session_state.responses.get(key,""))

    if st.button(texts['BUTTONS']['start']):
        if any(not st.session_state.responses[k] for k in texts['METADATA']):
            st.error("Please fill all mandatory fields." if language=="English" else "कृपया सभी अनिवार्य फ़ील्ड भरें।" if language=="हिन्दੀ" else "ਕਿਰਪਾ ਕਰਕੇ ਸਾਰੇ ਜ਼ਰੂਰੀ ਫੀਲਡ ਭਰੋ।")
        else:
            next_page()

# ======================
# Pages 1..N: Questions
# ======================
elif 1 <= st.session_state.page <= len(texts['QUESTIONS']):
    q_index = st.session_state.page - 1
    question, options = texts['QUESTIONS'][q_index]

    # Page header
    st.subheader(
        f"Question {q_index+1} / {len(texts['QUESTIONS'])}" if language=="English" 
        else f"प्रश्न {q_index+1} / {len(texts['QUESTIONS'])}" if language=="हिन्दी" 
        else f"ਸਵਾਲ {q_index+1} / {len(texts['QUESTIONS'])}"
    )
    st.write(question)

    # Initialize session_state key safely
    key_name = f"question_{q_index}"
    if key_name not in st.session_state:
        # Initialize with previously saved response or empty list
        st.session_state[key_name] = st.session_state.responses.get(question, [])

    # Multiselect widget (use key only, no default)
    selected_options = st.multiselect(
        "Select option(s):" if language=="English" 
        else "विकल्प चुनें:" if language=="हिन्दी" 
        else "ਵਿਕਲਪ ਚੁਣੋ:", 
        options, 
        key=key_name
    )

    # Update main responses
    st.session_state.responses[question] = st.session_state[key_name]

    # Helper function for Next button
    def handle_next(question):
        if st.session_state.responses.get(question):
            next_page()
        else:
            st.error(
                "Please answer this question before proceeding." if language=="English" 
                else "कृपया अगले प्रश्न पर जाने से पहले उत्तर दें।" if language=="हिन्दी" 
                else "ਕਿਰਪਾ ਕਰਕੇ ਅਗਲੇ ਸਵਾਲ 'ਤੇ ਜਾਣ ਤੋਂ ਪਹਿਲਾਂ ਜਵਾਬ ਦਿਓ।"
            )

    # Navigation buttons
    col1, col2 = st.columns([1, 1])
    with col1:
        st.button(texts['BUTTONS']['prev'], on_click=prev_page)
    with col2:
        st.button(texts['BUTTONS']['next'], on_click=lambda: handle_next(question))

# Last Page: Submit
else:
    if st.button(texts['BUTTONS']['submit']):
        submit_survey()
