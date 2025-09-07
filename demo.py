import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider
import sounddevice as sd
import time
from scipy.io import wavfile
import tkinter as tk
from tkinter import filedialog
import os

class SoundWaveVisualizer:
    def __init__(self):
        # Setup figure and axes
        self.fig, (self.ax1, self.ax2, self.ax3) = plt.subplots(3, 1, figsize=(16, 12))
        self.fig.suptitle('Sound Waves Visualizer - Customizable Axes', fontsize=16, fontweight='bold')
        
        # Default axis ranges
        self.x_range = 4 * np.pi
        self.y_range = 2.0
        self.wave_speed = 2.0
        self.wave_frequency = 2.0
        
        # Setup plots
        self.setup_plots()
        
        # Animation variables
        self.x = np.linspace(0, self.x_range, 1000)
        self.t = 0
        self.current_animation = None
        self.is_looping = False
        self.current_audio_data = None
        self.current_sample_rate = 44100
        self.current_file_name = "No file loaded"
        
        # Add interactive buttons and sliders
        self.setup_controls()
        
        # Educational annotations
        self.add_annotations()
        
        plt.tight_layout()
        plt.subplots_adjust(bottom=0.35)
    
    def setup_plots(self):
        """Initialize all wave plots with current axis ranges"""
        # Standing wave plot (Melodious sound)
        self.ax1.set_title("🎵 Melodious Sound - Standing Wave Pattern", fontsize=12, color='blue')
        self.ax1.set_ylim(-self.y_range, self.y_range)
        self.ax1.set_xlim(0, self.x_range)
        self.ax1.grid(True, alpha=0.3)
        self.ax1.set_ylabel('Amplitude')
        self.standing_line, = self.ax1.plot([], [], 'b-', lw=2, label='Standing Wave')
        self.ax1.legend()
        
        # Travelling wave plot (Noisy sound)
        self.ax2.set_title("🔊 Noisy Sound - Travelling Wave Pattern", fontsize=12, color='red')
        self.ax2.set_ylim(-self.y_range, self.y_range)
        self.ax2.set_xlim(0, self.x_range)
        self.ax2.grid(True, alpha=0.3)
        self.ax2.set_ylabel('Amplitude')
        self.travelling_line, = self.ax2.plot([], [], 'r-', lw=2, label='Travelling Wave')
        self.ax2.legend()
        
        # Uploaded audio plot
        self.ax3.set_title("📁 Uploaded Audio File - Waveform", fontsize=12, color='green')
        self.ax3.set_ylim(-1, 1)
        self.ax3.grid(True, alpha=0.3)
        self.ax3.set_xlabel('Position')
        self.ax3.set_ylabel('Amplitude')
        self.audio_line, = self.ax3.plot([], [], 'g-', lw=1, label='Uploaded Audio')
        self.ax3.legend()
    
    def setup_controls(self):
        """Create interactive buttons and sliders"""
        # Button area
        ax_melodious = plt.axes([0.1, 0.05, 0.15, 0.06])
        self.btn_melodious = Button(ax_melodious, '🎹 Melodious', color='lightblue')
        self.btn_melodious.on_clicked(self.play_melodious)
        
        ax_noisy = plt.axes([0.1, 0.12, 0.15, 0.06])
        self.btn_noisy = Button(ax_noisy, '📢 Noisy', color='lightcoral')
        self.btn_noisy.on_clicked(self.play_noisy)
        
        ax_upload = plt.axes([0.1, 0.19, 0.15, 0.06])
        self.btn_upload = Button(ax_upload, '📁 Upload Audio', color='lightgreen')
        self.btn_upload.on_clicked(self.upload_audio)
        
        ax_play_uploaded = plt.axes([0.27, 0.05, 0.15, 0.06])
        self.btn_play_uploaded = Button(ax_play_uploaded, '▶️ Play Uploaded', color='lightgreen')
        self.btn_play_uploaded.on_clicked(self.play_uploaded)
        
        ax_loop = plt.axes([0.27, 0.12, 0.15, 0.06])
        self.btn_loop = Button(ax_loop, '🔁 Loop: OFF', color='lightyellow')
        self.btn_loop.on_clicked(self.toggle_loop)
        
        ax_stop = plt.axes([0.27, 0.19, 0.15, 0.06])
        self.btn_stop = Button(ax_stop, '⏹️ Stop All', color='lightgray')
        self.btn_stop.on_clicked(self.stop_sound)
        
        # Slider area - X Axis Control
        ax_x_slider = plt.axes([0.5, 0.25, 0.35, 0.03])
        self.x_slider = Slider(ax_x_slider, 'X Range (π)', 1, 20, valinit=4, valstep=0.5)
        self.x_slider.on_changed(self.update_x_range)
        
        # Slider area - Y Axis Control
        ax_y_slider = plt.axes([0.5, 0.20, 0.35, 0.03])
        self.y_slider = Slider(ax_y_slider, 'Y Range', 0.5, 5, valinit=2, valstep=0.1)
        self.y_slider.on_changed(self.update_y_range)
        
        # Slider area - Wave Speed Control
        ax_speed_slider = plt.axes([0.5, 0.15, 0.35, 0.03])
        self.speed_slider = Slider(ax_speed_slider, 'Wave Speed', 0.1, 5, valinit=2, valstep=0.1)
        self.speed_slider.on_changed(self.update_wave_speed)
        
        # Slider area - Wave Frequency Control
        ax_freq_slider = plt.axes([0.5, 0.10, 0.35, 0.03])
        self.freq_slider = Slider(ax_freq_slider, 'Wave Frequency', 0.1, 5, valinit=2, valstep=0.1)
        self.freq_slider.on_changed(self.update_wave_frequency)
        
        # Slider area - Time Step Control (animation speed)
        ax_time_slider = plt.axes([0.5, 0.05, 0.35, 0.03])
        self.time_slider = Slider(ax_time_slider, 'Time Step', 0.01, 0.2, valinit=0.05, valstep=0.01)
        self.time_slider.on_changed(self.update_time_step)
        
        # Status and info areas
        self.status_text = plt.figtext(0.1, 0.28, "Status: Ready", fontsize=10, 
                                      bbox=dict(boxstyle="round", facecolor="white", alpha=0.7))
        
        self.file_info_text = plt.figtext(0.1, 0.25, f"File: {self.current_file_name}", fontsize=10,
                                         bbox=dict(boxstyle="round", facecolor="white", alpha=0.7))
        
        self.axis_info_text = plt.figtext(0.1, 0.22, f"X: {self.x_range:.1f}π, Y: ±{self.y_range:.1f}", fontsize=10,
                                         bbox=dict(boxstyle="round", facecolor="white", alpha=0.7))
    
    def update_x_range(self, val):
        """Update X axis range"""
        self.x_range = val * np.pi
        self.x = np.linspace(0, self.x_range, 1000)
        self.ax1.set_xlim(0, self.x_range)
        self.ax2.set_xlim(0, self.x_range)
        self.axis_info_text.set_text(f"X: {val:.1f}π, Y: ±{self.y_range:.1f}")
        self.update_status(f"X range: {val:.1f}π")
        plt.draw()
    
    def update_y_range(self, val):
        """Update Y axis range"""
        self.y_range = val
        self.ax1.set_ylim(-self.y_range, self.y_range)
        self.ax2.set_ylim(-self.y_range, self.y_range)
        self.axis_info_text.set_text(f"X: {self.x_range/np.pi:.1f}π, Y: ±{self.y_range:.1f}")
        self.update_status(f"Y range: ±{val:.1f}")
        plt.draw()
    
    def update_wave_speed(self, val):
        """Update wave speed"""
        self.wave_speed = val
        self.update_status(f"Wave speed: {val:.1f}")
    
    def update_wave_frequency(self, val):
        """Update wave frequency"""
        self.wave_frequency = val
        self.update_status(f"Wave frequency: {val:.1f}")
    
    def update_time_step(self, val):
        """Update animation time step"""
        self.time_step = val
        self.update_status(f"Time step: {val:.2f}")
    
    def add_annotations(self):
        """Add educational text explanations"""
        standing_text = """• Fixed nodes
• Clear pattern  
• Pure tones
• Energy stationary"""
        
        travelling_text = """• Wave moves
• Carries energy  
• Represents noise
• No fixed pattern"""
        
        uploaded_text = """• Real audio
• Complex patterns
• Compare waves
• Loop analysis"""
        
        controls_text = """• Adjust X/Y ranges
• Control wave speed
• Change frequency
• Modify time step"""
        
        self.ax1.text(0.02, 0.98, standing_text, transform=self.ax1.transAxes, 
                     fontsize=9, verticalalignment='top', 
                     bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))
        
        self.ax2.text(0.02, 0.98, travelling_text, transform=self.ax2.transAxes, 
                     fontsize=9, verticalalignment='top', 
                     bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.5))
        
        self.ax3.text(0.02, 0.98, uploaded_text, transform=self.ax3.transAxes, 
                     fontsize=9, verticalalignment='top', 
                     bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))
        
        # Add controls explanation
        plt.figtext(0.5, 0.30, "🎛️ Visualization Controls:", fontsize=11, fontweight='bold', 
                   bbox=dict(boxstyle="round", facecolor="lightgray", alpha=0.7))
    
    def update_status(self, message):
        """Update status message"""
        self.status_text.set_text(f"Status: {message}")
        plt.draw()
    
    def update_file_info(self, message):
        """Update file information"""
        self.file_info_text.set_text(f"File: {message}")
        plt.draw()
    
    def upload_audio(self, event):
        """Open file dialog to upload audio file"""
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        file_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[("WAV Files", "*.wav"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                self.update_status("Loading audio file...")
                sample_rate, audio_data = wavfile.read(file_path)
                
                if len(audio_data.shape) > 1:
                    audio_data = audio_data.mean(axis=1)
                
                audio_data = audio_data.astype(np.float32)
                max_val = np.max(np.abs(audio_data))
                if max_val > 0:
                    audio_data = audio_data / max_val
                
                self.current_audio_data = audio_data
                self.current_sample_rate = sample_rate
                self.current_file_name = os.path.basename(file_path)
                
                max_display_samples = min(len(audio_data), 5 * sample_rate)
                time_axis = np.linspace(0, max_display_samples/sample_rate, max_display_samples)
                self.audio_line.set_data(time_axis, audio_data[:max_display_samples])
                self.ax3.set_xlim(0, max_display_samples/sample_rate)
                self.ax3.set_title(f"📁 {self.current_file_name} - {sample_rate}Hz")
                
                self.update_status(f"Loaded: {self.current_file_name}")
                self.update_file_info(f"{self.current_file_name} ({sample_rate}Hz)")
                plt.draw()
                
            except Exception as e:
                self.update_status(f"Error: {str(e)}")
                self.update_file_info("Load failed")
    
    def play_uploaded(self, event):
        """Play the uploaded audio file"""
        if self.current_audio_data is not None:
            self.update_status("Playing uploaded audio...")
            self.play_sound(self.current_audio_data, self.current_sample_rate)
            self.animate_audio_playback()
        else:
            self.update_status("No audio file uploaded!")
    
    def animate_audio_playback(self):
        """Animate the audio waveform during playback"""
        if self.current_animation:
            self.current_animation.event_source.stop()
        
        total_samples = len(self.current_audio_data)
        playback_start_time = time.time()
        
        def update_audio_playback(frame):
            try:
                elapsed_time = time.time() - playback_start_time
                current_sample = int(elapsed_time * self.current_sample_rate) % total_samples
                
                window_samples = 2 * self.current_sample_rate
                start = max(0, current_sample - window_samples // 2)
                end = min(total_samples, current_sample + window_samples // 2)
                
                if end > start:
                    time_axis = np.linspace(start/self.current_sample_rate, 
                                          end/self.current_sample_rate, 
                                          end - start)
                    self.audio_line.set_data(time_axis, self.current_audio_data[start:end])
                    self.ax3.set_xlim(time_axis[0], time_axis[-1])
                    
                    if hasattr(self, 'cursor'):
                        self.cursor.remove()
                    current_time = current_sample / self.current_sample_rate
                    self.cursor = self.ax3.axvline(x=current_time, color='red', linestyle='--', alpha=0.8)
            
            except Exception as e:
                pass
            
            return self.audio_line,
        
        self.current_animation = FuncAnimation(self.fig, update_audio_playback, 
                                              interval=100, blit=True, cache_frame_data=False)
        plt.draw()
    
    def toggle_loop(self, event):
        """Toggle looping mode"""
        self.is_looping = not self.is_looping
        if self.is_looping:
            self.btn_loop.label.set_text('🔁 Loop: ON')
            self.btn_loop.color = 'lightgreen'
            self.update_status("Looping enabled")
        else:
            self.btn_loop.label.set_text('🔁 Loop: OFF')
            self.btn_loop.color = 'lightyellow'
            self.update_status("Looping disabled")
        plt.draw()
    
    def generate_melodious_sound(self, duration=2.0, freq=440):
        """Generate a pure tone (A4 note)"""
        t = np.linspace(0, duration, int(44100 * duration))
        wave = 0.8 * np.sin(2 * np.pi * freq * t)
        return wave
    
    def generate_noisy_sound(self, duration=2.0):
        """Generate white noise"""
        return np.random.uniform(-0.8, 0.8, int(44100 * duration))
    
    def play_sound(self, wave, samplerate=44100):
        """Play sound using sounddevice"""
        try:
            sd.stop()
            sd.play(wave, samplerate=samplerate)
        except Exception as e:
            self.update_status(f"Audio error: {e}")
    
    def stop_sound(self, event=None):
        """Stop currently playing sound"""
        sd.stop()
        self.update_status("Playback stopped")
        if self.current_animation:
            self.current_animation.event_source.stop()
        
        if hasattr(self, 'cursor'):
            try:
                self.cursor.remove()
            except:
                pass
    
    def play_melodious(self, event):
        """Play melodious sound and show standing wave"""
        wave = self.generate_melodious_sound()
        self.play_sound(wave)
        self.animate_standing_wave()
        self.update_status("Playing melodious sound")
    
    def play_noisy(self, event):
        """Play noisy sound and show travelling wave"""
        wave = self.generate_noisy_sound()
        self.play_sound(wave)
        self.animate_travelling_wave()
        self.update_status("Playing noisy sound")
    
    def standing_wave_func(self, x, t):
        """Standing wave equation"""
        return np.sin(x) * np.cos(2 * np.pi * self.wave_frequency * t)
    
    def travelling_wave_func(self, x, t):
        """Travelling wave equation"""
        return np.sin(x - self.wave_speed * t)
    
    def animate_standing_wave(self):
        """Animate standing wave pattern"""
        if self.current_animation:
            self.current_animation.event_source.stop()
        
        def update_standing(frame):
            self.t += getattr(self, 'time_step', 0.05)
            y = self.standing_wave_func(self.x, self.t)
            self.standing_line.set_data(self.x, y)
            return self.standing_line,
        
        self.current_animation = FuncAnimation(self.fig, update_standing, frames=100, 
                                              interval=50, blit=True, repeat=True)
        plt.draw()
    
    def animate_travelling_wave(self):
        """Animate travelling wave pattern"""
        if self.current_animation:
            self.current_animation.event_source.stop()
        
        def update_travelling(frame):
            self.t += getattr(self, 'time_step', 0.05)
            y = self.travelling_wave_func(self.x, self.t)
            self.travelling_line.set_data(self.x, y)
            return self.travelling_line,
        
        self.current_animation = FuncAnimation(self.fig, update_travelling, frames=100, 
                                              interval=50, blit=True, repeat=True)
        plt.draw()
    
    def show(self):
        """Display the visualizer"""
        plt.show()

# 🚀 Run the visualizer
if __name__ == "__main__":
    print("Starting Advanced Sound Wave Visualizer with Axis Controls...")
    print("🎛️ New Features:")
    print("• X Range Slider - Adjust wave spacing")
    print("• Y Range Slider - Control amplitude scale")  
    print("• Wave Speed Slider - Change travel speed")
    print("• Frequency Slider - Modify wave frequency")
    print("• Time Step Slider - Adjust animation speed")
    print("\nDrag sliders to customize the visualization!")
    
    visualizer = SoundWaveVisualizer()
    visualizer.show()