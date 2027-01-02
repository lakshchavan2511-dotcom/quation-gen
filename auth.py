import streamlit as st
import hmac


DEFAULT_USERNAME = "laksh"
DEFAULT_PASSWORD = "laksh"


def check_login(username, password):
    username_valid = hmac.compare_digest(
        str(username),
        DEFAULT_USERNAME
    )

    password_valid = hmac.compare_digest(
        str(password),
        DEFAULT_PASSWORD
    )

    return username_valid and password_valid


def login_page():
    st.markdown("""
    <style>
    .login-card {
        background: rgba(255,255,255,0.07);
        border: 1px solid rgba(255,255,255,0.18);
        border-radius: 22px;
        padding: 30px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        backdrop-filter: blur(18px);
        text-align: center;
    }

    .login-title {
        font-size: 32px;
        font-weight: 800;
        background: linear-gradient(90deg,#a78bfa,#38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    </style>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.5, 1])

    with center:
        st.markdown("""
        <div class="login-card">
            <div class="login-title">EXAMFORGE AI</div>
            <p>Smart Question Paper Generator</p>
            <p>Secure Admin Login</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input(
                "Username",
                placeholder="Enter username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:
                if check_login(username, password):
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = username
                    st.rerun()
                else:
                    st.error("Invalid username or password.")


def logout():
    st.session_state["logged_in"] = False
    st.session_state.pop("username", None)
    st.rerun()
