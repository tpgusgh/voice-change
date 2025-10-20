import numpy as np
import sounddevice as sd
from scipy import signal

# 오디오 설정
SAMPLE_RATE = 44100  # 샘플레이트 (Hz)
BLOCK_SIZE = 2048    # 오디오 블록 크기
PITCH_SHIFT = 1.5    # 피치 변경 비율 (1.0 = 원본, >1.0 = 높게, <1.0 = 낮게)


# 피치 시프팅: 간단한 방법으로 샘플을 리샘플링
def pitch_shift(audio, shift_factor):
    indices = np.round(np.arange(0, len(audio), shift_factor))
    indices = indices[indices < len(audio)].astype(int)
    return audio[indices]

def callback(indata, outdata, frames, time, status):
    if status:
        print(status)
    
    # 입력 오디오 데이터를 처리
    audio = indata[:, 0]  # 첫 번째 채널만 사용
    shifted_audio = pitch_shift(audio, PITCH_SHIFT)
    
    # 출력 데이터 크기 맞추기
    if len(shifted_audio) < frames:
        shifted_audio = np.pad(shifted_audio, (0, frames - len(shifted_audio)), 'constant')
    else:
        shifted_audio = shifted_audio[:frames]
    
    # 모노 출력 (1채널)
    outdata[:, 0] = shifted_audio

# 실시간 오디오 스트림 시작 (모노 입력/출력)
with sd.Stream(samplerate=SAMPLE_RATE, blocksize=BLOCK_SIZE, channels=1, callback=callback):
    print("마이크로 말하면 피치가 변조된 소리가 출력됩니다. 종료하려면 Ctrl+C를 누르세요.")
    try:
        while True:
            sd.sleep(100)
    except KeyboardInterrupt:
        print("종료합니다.")