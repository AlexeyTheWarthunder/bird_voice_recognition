import numpy as np
import librosa

sample_rate = 22050
N_FFT = 2048
HOP_LENGTH = 512
N_MFCC = 13

def load_audio(path):
    y, sr = librosa.load(path, sr=sample_rate, mono=True)
    return y, sr

def extract_features(y, sr):
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=N_MFCC, n_fft=N_FFT, hop_length=HOP_LENGTH)
    delta = librosa.feature.delta(mfcc)
    features = np.vstack((mfcc, delta))
    return features

def find_best_segment(template_features, audio_features):
    X = template_features.astype(np.float64)
    Y = audio_features.astype(np.float64)
    if X.size == 0 or Y.size == 0:
        return None, 0, 0
    D, wp = librosa.sequence.dtw(X, Y, metric="euclidean", subseq=True, backtrack=True)
    best_cost = np.nanmin(D[-1, :])
    if np.isnan(best_cost) or np.isinf(best_cost):
        return None, 0, 0
    start_frame = int(np.min(wp[:, 1]))
    end_frame = int(np.max(wp[:, 1]))
    segment = Y[:, start_frame : end_frame + 1]
    return segment, start_frame, end_frame

def compare_segments(seg_a, seg_b):
    if seg_a is None or seg_b is None or seg_a.size == 0 or seg_b.size == 0:
        return float("-inf")
    a = seg_a.astype(np.float64)
    b = seg_b.astype(np.float64)
    D, _ = librosa.sequence.dtw(a, b, metric="euclidean", subseq=False, backtrack=True)
    cost = float(D[-1, -1])
    n = max(a.shape[1], b.shape[1], 1)
    normalized = cost / n
    return -normalized

def get_template_features(template_path):
    y, sr = load_audio(template_path)
    return extract_features(y, sr)

def get_best_segment_from_audio(audio_path, template_features):
    y, sr = load_audio(audio_path)
    audio_feat = extract_features(y, sr)
    seg, _, _ = find_best_segment(template_features, audio_feat)
    return seg