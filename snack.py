import sys
import subprocess
import threading
import os
import streamlit.components.v1 as components

# Install streamlit jika belum ada
try:
    import streamlit as st
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
    import streamlit as st


def run_ffmpeg(video_path, stream_url, log_callback, is_vertical=False):
    """
    Menjalankan proses FFmpeg untuk streaming ke RTMP SnackVideo.
    """
    scale = "-vf scale=720:1280" if is_vertical else ""
    cmd = [
        "ffmpeg", "-re", "-stream_loop", "-1", "-i", video_path,
        "-c:v", "libx264", "-preset", "veryfast", "-b:v", "2500k",
        "-maxrate", "2500k", "-bufsize", "5000k",
        "-g", "60", "-keyint_min", "60",
        "-c:a", "aac", "-b:a", "128k",
        "-f", "flv"
    ]
    if scale:
        cmd += scale.split()
    cmd.append(stream_url)

    log_callback(f"Menjalankan FFmpeg: {' '.join(cmd)}")
    try:
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in process.stdout:
            log_callback(line.strip())
        process.wait()
    except Exception as e:
        log_callback(f"Error: {e}")
    finally:
        log_callback("Streaming selesai atau dihentikan.")


def main():
    st.set_page_config(
        page_title="SnackVideo Live Streaming",
        page_icon="🎥",
        layout="wide"
    )
    st.title("🎥 Live Streaming ke SnackVideo")

    st.markdown(
        """
        ### 📌 Cara mendapatkan RTMP URL & Stream Key SnackVideo
        1. Buka aplikasi **SnackVideo** di HP kamu  
        2. Masuk menu **Go Live (Mulai Siaran)**  
        3. Pilih opsi **Stream dengan OBS/Software**  
        4. Kamu akan mendapatkan **RTMP URL** dan **Stream Key**  
        5. Satukan jadi 1 URL lengkap, contoh:  
           ```
           rtmp://push.snackvideo.com/live/STREAM_KEY_KAMU
           ```
        6. Masukkan ke kolom di bawah 👇
        """
    )

    # Bagian iklan (opsional)
    show_ads = st.checkbox("Tampilkan Iklan", value=True)
    if show_ads:
        st.subheader("Iklan Sponsor")
        components.html(
            """
            <div style="background:#f0f2f6;padding:20px;border-radius:10px;text-align:center">
                <p style="color:#888">Iklan akan muncul di sini</p>
            </div>
            """,
            height=300
        )

    # List video yang ada di folder
    video_files = [f for f in os.listdir('.') if f.endswith(('.mp4', '.flv'))]

    st.write("🎬 Pilih Video:")
    selected_video = st.selectbox("Pilih dari file yang tersedia", video_files) if video_files else None

    uploaded_file = st.file_uploader("Atau upload video baru (mp4/flv - codec H264/AAC)", type=['mp4', 'flv'])

    if uploaded_file:
        with open(uploaded_file.name, "wb") as f:
            f.write(uploaded_file.read())
        st.success("✅ Video berhasil diupload!")
        video_path = uploaded_file.name
    elif selected_video:
        video_path = selected_video
    else:
        video_path = None

    # Input RTMP SnackVideo
    stream_url = st.text_input("Masukkan RTMP URL + Stream Key SnackVideo (contoh: rtmp://push.snackvideo.com/live/xxxxxx)")

    is_vertical = st.checkbox("Mode Vertikal (720x1280)", value=True)

    # Tempat log
    log_placeholder = st.empty()
    logs = []

    def log_callback(msg):
        logs.append(msg)
        try:
            log_placeholder.text("\n".join(logs[-20:]))
        except:
            print(msg)

    if 'ffmpeg_thread' not in st.session_state:
        st.session_state['ffmpeg_thread'] = None

    # Tombol Start
    if st.button("🚀 Mulai Streaming"):
        if not video_path or not stream_url:
            st.error("⚠️ Video dan RTMP URL wajib diisi!")
        else:
            st.session_state['ffmpeg_thread'] = threading.Thread(
                target=run_ffmpeg, args=(video_path, stream_url, log_callback, is_vertical), daemon=True)
            st.session_state['ffmpeg_thread'].start()
            st.success("✅ Streaming dimulai ke SnackVideo!")

    # Tombol Stop
    if st.button("⛔ Hentikan Streaming"):
        os.system("pkill ffmpeg")
        st.warning("⚠️ Streaming dihentikan!")

    log_placeholder.text("\n".join(logs[-20:]))


if __name__ == '__main__':
    main()
