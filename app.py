import streamlit as st
from pathlib import Path

# -------------------------------------------------
# CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="Secure File Manager",
    page_icon="🔐",
    layout="wide"
)

try:
    ADMIN_PASSWORD = st.secrets["ADMIN_PASSWORD"]
except Exception:
    ADMIN_PASSWORD = "admin123"   # local default password


BASE_DIR = Path("user_data")
ADMIN_DIR = BASE_DIR / "admin_files"
PUBLIC_DIR = BASE_DIR / "public_files"

ADMIN_DIR.mkdir(parents=True, exist_ok=True)
PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------
# AUTHENTICATION
# -------------------------------------------------

st.sidebar.header("🔑 Login")
password = st.sidebar.text_input("Admin Password", type="password")

IS_ADMIN = password == ADMIN_PASSWORD

if IS_ADMIN:
    st.sidebar.success("Admin Mode")
else:
    st.sidebar.info("Public Demo Mode")

# -------------------------------------------------
# UTILITIES
# -------------------------------------------------

def list_files():
    if IS_ADMIN:
        return list(ADMIN_DIR.glob("*")) + list(PUBLIC_DIR.glob("*"))
    return list(PUBLIC_DIR.glob("*"))

def can_modify(file_path):
    if file_path.parent == ADMIN_DIR and not IS_ADMIN:
        return False
    return True

def admin_only():
    if not IS_ADMIN:
        st.error("🔒 Admin login required")
        st.stop()

# -------------------------------------------------
# UI
# -------------------------------------------------

st.title("🔐 Secure File & Folder Manager")
st.caption("Public Playground + Admin Control")

menu = st.sidebar.radio(
    "Choose Action",
    [
        "📁 View Files",
        "📄 Create File",
        "📖 Read File",
        "📝 Update File",
        "🗑️ Delete File (Admin Only)"
    ]
)

# -------------------------------------------------
# VIEW FILES
# -------------------------------------------------

if menu == "📁 View Files":
    st.subheader("Available Files")

    st.markdown("### 🌍 Public Files")
    for f in PUBLIC_DIR.glob("*"):
        st.markdown(f"📄 {f.name}")

    if IS_ADMIN:
        st.markdown("### 🔒 Admin Files")
        for f in ADMIN_DIR.glob("*"):
            st.markdown(f"📄 {f.name}")

# -------------------------------------------------
# CREATE FILE
# -------------------------------------------------

elif menu == "📄 Create File":
    target_dir = ADMIN_DIR if IS_ADMIN else PUBLIC_DIR

    st.subheader("Create New File")
    name = st.text_input("File name")
    content = st.text_area("File content")

    if st.button("Create File"):
        if not name:
            st.warning("File name required")
        else:
            path = target_dir / name
            if path.exists():
                st.error("File already exists")
            else:
                path.write_text(content)
                st.success(f"File created in `{target_dir.name}`")

# -------------------------------------------------
# READ FILE
# -------------------------------------------------

elif menu == "📖 Read File":
    files = list_files()

    if files:
        file = st.selectbox("Select file", files)
        st.code(file.read_text())
    else:
        st.info("No files available")

# -------------------------------------------------
# UPDATE FILE
# -------------------------------------------------

elif menu == "📝 Update File":
    files = list_files()

    if files:
        file = st.selectbox("Select file", files)

        if not can_modify(file):
            st.error("🔒 Admin file — login required")
            st.stop()

        st.code(file.read_text())
        mode = st.radio("Update Mode", ["Overwrite", "Append"])
        new_data = st.text_area("New content")

        if st.button("Update"):
            if mode == "Overwrite":
                file.write_text(new_data)
            else:
                with open(file, "a") as f:
                    f.write("\n" + new_data)
            st.success("File updated successfully")
    else:
        st.info("No files available")

# -------------------------------------------------
# DELETE FILE (ADMIN ONLY)
# -------------------------------------------------

elif menu == "🗑️ Delete File (Admin Only)":
    admin_only()

    files = list_files()

    if files:
        file = st.selectbox("Select file to delete", files)
        confirm = st.checkbox("I confirm deletion")

        if st.button("Delete"):
            if confirm:
                file.unlink()
                st.success("File deleted")
            else:
                st.warning("Please confirm deletion")
    else:
        st.info("No files available")
