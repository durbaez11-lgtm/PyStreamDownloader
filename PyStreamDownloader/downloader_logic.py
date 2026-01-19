import os
from pytubefix import YouTube
from pytubefix.exceptions import RegexMatchError, VideoUnavailable

class VideoManager:
    def __init__(self):
        self.current_yt = None

    def validar_link(self, url):
        try:
            self.current_yt = YouTube(url)
            self.current_yt.check_availability()
            return True, self.current_yt.title, self.current_yt.length, self.current_yt.thumbnail_url
        except (RegexMatchError, VideoUnavailable):
            return False, None, None, None
        except Exception as e:
            return False, f"Error: {e}", None, None

    def descargar(self, url, carpeta_destino, es_audio_solo, on_progress_callback, on_complete_callback):
        try:
            yt = YouTube(url, on_progress_callback=on_progress_callback, on_complete_callback=on_complete_callback)
            
            if es_audio_solo:
                stream = yt.streams.filter(only_audio=True).first()
                out_file = stream.download(output_path=carpeta_destino)
                base, ext = os.path.splitext(out_file)
                new_file = base + '.mp3'
                if os.path.exists(new_file):
                    os.remove(new_file)
                os.rename(out_file, new_file)
            else:
                stream = yt.streams.get_highest_resolution()
                stream.download(output_path=carpeta_destino)
            
            return True, "OK"
        except Exception as e:
            return False, str(e)