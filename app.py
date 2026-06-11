import streamlit as st
from supabase import create_client, Client

# --- BULUT BAĞLANTISI ---
@st.cache_resource
def init_connection():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)

supabase: Client = init_connection()

# --- VERİ İŞLEMLERİ ---
def create_poll(creator, question, opt1, opt2):
    # Anket sorusunu kaydet
    poll_data = supabase.table("polls").insert({"creator": creator, "question": question}).execute()
    poll_id = poll_data.data[0]['id']
    
    # Seçenekleri kaydet
    supabase.table("options").insert({"poll_id": poll_id, "option_name": opt1}).execute()
    supabase.table("options").insert({"poll_id": poll_id, "option_name": opt2}).execute()

def get_polls():
    return supabase.table("polls").select("*").execute().data

def get_options(poll_id):
    return supabase.table("options").select("*").eq("poll_id", poll_id).execute().data

def vote(option_id, current_votes):
    new_votes = current_votes + 1
    supabase.table("options").update({"votes": new_votes}).eq("id", option_id).execute()

# --- STREAMLIT ARAYÜZÜ ---
st.set_page_config(page_title="Kararsız App (Bulut)", page_icon="☁️", layout="centered")
st.title("☁️ Kararsızlık Çemberi (Canlı)")

# Kullanıcı Girişi
if 'username' not in st.session_state:
    st.session_state.username = None

if st.session_state.username is None:
    st.subheader("Sisteme Giriş")
    user_input = st.text_input("Kullanıcı Adı")
    if st.button("Giriş"):
        if user_input:
            st.session_state.username = user_input
            st.rerun()
else:
    st.sidebar.success(f"Aktif: {st.session_state.username}")
    if st.sidebar.button("Çıkış Yap"):
        st.session_state.username = None
        st.rerun()

    tab1, tab2 = st.tabs(["Oylama (Keşfet)", "Yeni Karar Odası"])

    # SEKME 1: OYLAMA
    with tab1:
        st.header("Başkalarının Kararsızlıkları")
        polls = get_polls()
        
        # Sadece başkalarının anketlerini filtrele
        other_polls = [p for p in polls if p['creator'] != st.session_state.username]
        
        if not other_polls:
            st.info("Şu an oylanacak yeni bir kararsızlık yok.")
        else:
            for poll in other_polls:
                with st.container():
                    st.write(f"**{poll['creator']} soruyor:** {poll['question']}")
                    opts = get_options(poll['id'])
                    
                    col1, col2 = st.columns(2)
                    if len(opts) >= 2:
                        opt1, opt2 = opts[0], opts[1]
                        
                        if col1.button(f"👈 {opt1['option_name']}", key=f"btn_{opt1['id']}"):
                            vote(opt1['id'], opt1['votes'])
                            st.toast("Oyun buluta kaydedildi!")
                        
                        if col2.button(f"{opt2['option_name']} 👉", key=f"btn_{opt2['id']}"):
                            vote(opt2['id'], opt2['votes'])
                            st.toast("Oyun buluta kaydedildi!")
                    st.divider()
    # SEKME 1: OYLAMA
    with tab1:
        st.header("Başkalarının Kararsızlıkları")
        
        # --- HATA AYIKLAMA İÇİN EKLENEN SATIR ---
        st.warning(f"Bağlanmaya çalışılan adres: {st.secrets['supabase']['url']}")
        # ---------------------------------------
        
        polls = get_polls()
    # SEKME 2: YENİ ANKET
    
    with tab2:
        st.header("Kararsızlığını Paylaş")
        q = st.text_input("Neyde kararsız kaldın?")
        
        col_a, col_b = st.columns(2)
        with col_a: o1 = st.text_input("Seçenek A")
        with col_b: o2 = st.text_input("Seçenek B")
            
        if st.button("🚀 Oylamaya Sun"):
            if q and o1 and o2:
                create_poll(st.session_state.username, q, o1, o2)
                st.success("Anket buluta yüklendi! Herkes anında görebilir.")
            else:
                st.error("Tüm alanları doldurmalısın.")
