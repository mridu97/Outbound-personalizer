import streamlit as st
import anthropic
import requests

st.set_page_config(page_title="AI Outbound Personalizer", page_icon="✉️", layout="centered")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #eef2f7;
    }

    .main-card {
        background: white;
        border-radius: 16px;
        padding: 2.5rem;
        max-width: 700px;
        margin: 2rem auto;
        box-shadow: 0 2px 16px rgba(0,0,0,0.07);
    }

    .tag {
        display: inline-block;
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(99, 102, 241, 0.25);
        color: #6366f1;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 1rem;
    }

    .output-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1.4rem;
        font-size: 14px;
        line-height: 1.75;
        color: #1e293b;
        white-space: pre-wrap;
        margin-top: 1rem;
    }

    .output-label {
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #94a3b8;
        margin-top: 1.5rem;
        margin-bottom: 0.4rem;
    }

    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background: #f8fafc !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 8px !important;
        font-size: 14px !important;
        color: #1e293b !important;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #6366f1 !important;
        box-shadow: none !important;
    }

    label {
        font-size: 13px !important;
        font-weight: 500 !important;
        color: #374151 !important;
    }

    .stButton > button {
        background: #6366f1 !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.65rem 1.5rem !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        width: 100% !important;
        margin-top: 0.5rem !important;
        transition: all 0.2s !important;
    }

    .stButton > button:hover {
        background: #4f46e5 !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(99,102,241,0.3) !important;
    }

    .stSpinner > div {
        border-top-color: #6366f1 !important;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="tag">AI-POWERED</div>', unsafe_allow_html=True)
st.markdown("## AI Outbound Personalizer")
st.markdown("Generate hyper-personalized cold emails using real prospect and company data.")

st.markdown("---")

prospect_name = st.text_input("Prospect's Name", placeholder="e.g. Nitin Gupta")
linkedin_url  = st.text_input("LinkedIn Profile URL", placeholder="e.g. https://www.linkedin.com/in/nitingupta/")
company_url   = st.text_input("Company Website URL", placeholder="e.g. https://flytbase.com/")
your_product  = st.text_area("Your Product / What You're Selling", placeholder="e.g. A SIEM solution that helps drone operations teams monitor security incidents...", height=110)

def scrape_url(url, api_key):
    try:
        response = requests.post(
            "https://api.firecrawl.dev/v1/scrape",
            headers={"Authorization": f"Bearer {api_key}"},
            json={"url": url, "formats": ["markdown"]},
            timeout=15
        )
        data = response.json()
        return data.get("data", {}).get("markdown", "")
    except:
        return ""

def generate_email(linkedin_text, company_text, prospect_name, your_product, anthropic_key):
    client = anthropic.Anthropic(api_key=anthropic_key)
    prompt = f"""
You are an expert B2B copywriter. Write a cold email to a prospect.

Here is what I know about the prospect from their LinkedIn:
{linkedin_text[:2000]}

Here is what their company does from their website:
{company_text[:2000]}

My product/service is: {your_product}
Prospect's name: {prospect_name}

Write a cold email that:
- Opens with something specific to their background or company (not generic)
- Uses their own industry language
- Connects their specific situation to what my product solves
- Has a soft CTA (just asking for a 15 min call)
- Is under 150 words
- Does NOT start with "I hope this email finds you well"

Return only the email, no explanation.
"""
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text

if st.button("Generate Email"):
    if not prospect_name or not linkedin_url or not company_url or not your_product:
        st.error("Please fill in all four fields before generating.")
    else:
        anthropic_key = st.secrets["ANTHROPIC_API_KEY"]
        firecrawl_key = st.secrets["FIRECRAWL_API_KEY"]

        with st.spinner("Scraping LinkedIn and company website..."):
            linkedin_text = scrape_url(linkedin_url, firecrawl_key)
            company_text  = scrape_url(company_url, firecrawl_key)

        with st.spinner("Writing your personalized email..."):
            email = generate_email(linkedin_text, company_text,
                                   prospect_name, your_product, anthropic_key)

        st.markdown('<div class="output-label">Generated Email</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="output-box">{email}</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.code(email, language=None)
        st.caption("👆 Click the copy icon on the top right of the box above to copy the email.")
