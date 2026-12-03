from numpy.ma.core import maximum

from .signal_model import *
import math

def add_signals(signals):
    first_signal = signals[0]

    for signal in signals:
        if signal.n != first_signal.n:
            raise ValueError("Signals must have the same number of samples")

    for signal in signals:
        if signal.indices != first_signal.indices:
            raise ValueError("Signals must have the same indices")

    ans=Signal(first_signal.signal_type, first_signal.is_periodic, first_signal.n)
    ans.indices = first_signal.indices.copy()

    for i in range(first_signal.n):
        total=0

        for signal in signals:
            total+= signal.samples[i]
        ans.samples.append(total)

    return ans

def subtract_signals(signals):
    first_signal = signals[0]

    for signal in signals:
        if signal.n != first_signal.n:
            raise ValueError("Signals must have the same number of samples")

    for signal in signals:
        if signal.indices != first_signal.indices:
            raise ValueError("Signals must have the same indices")

    ans = Signal(first_signal.signal_type, first_signal.is_periodic, first_signal.n)
    ans.indices = first_signal.indices.copy()

    for i in range(first_signal.n):
        total = first_signal.samples[i]

        for j in range(1, len(signals)):
            total -= signals[j].samples[i]

        ans.samples.append(abs(total))

    return ans

def multiply_signal(signal, const):
    ans = Signal(signal.signal_type, signal.is_periodic, signal.n)

    ans.indices = signal.indices.copy()

    for sample in signal.samples:
        ans.samples.append(const*sample)

    return ans

def square_signal(signal):
    ans=Signal(signal.signal_type, signal.is_periodic, signal.n)

    ans.indices = signal.indices.copy()

    for sample in signal.samples:
        ans.samples.append(sample**2)

    return ans

def normalize_signal(signal, option):
    ans = Signal(signal.signal_type, signal.is_periodic, signal.n)
    ans.indices = signal.indices.copy()

    minimum = min(signal.samples)
    maximum = max(signal.samples)

    if maximum == minimum:
        for sample in signal.samples:
            ans.samples.append(0)
        return ans

    for sample in signal.samples:
        if option == "-1 to 1":
            value = 2*(sample-minimum)/(maximum-minimum)-1
        else:
            value = (sample-minimum)/(maximum-minimum)
        ans.samples.append(value)
    return ans


def accumulate_signal(signal):
    ans = Signal(signal.signal_type, signal.is_periodic, signal.n)
    ans.indices = signal.indices.copy()

    total = 0
    for sample in signal.samples:
        total += sample
        ans.samples.append(total)

    return ans

def dft(signal, sampling_frequency):
    n = len(signal.samples)
    if n == 0:
        raise ValueError("Signal has no samples")

    if sampling_frequency <= 0:
        raise ValueError("Sampling frequency has to be positive")

    frequencies = []
    amplitudes = []
    phases = []
    for k in range(n):
        real = 0
        imagin = 0
        for i in range(n):
            angel = 2*math.pi*k*i/n
            real += signal.samples[i]*math.cos(angel)
            imagin -= signal.samples[i]*math.sin(angel)
        amplitude = math.sqrt(real**2+imagin**2)
        phase=math.atan2(imagin,real)

        frequencies.append(k * sampling_frequency / n)
        amplitudes.append(amplitude)
        phases.append(phase)

    return frequencies, amplitudes, phases


def normalize_amplitudes(amplitudes):
    maximum = max(amplitudes)
    if maximum == 0:
        return [0] * len(amplitudes)
    return [amplitude / maximum for amplitude in amplitudes]

def get_dominant_frequencies(frequencies, normalized_amplitudes):
    dominant=[]
    for frequency, amplitude in zip(frequencies, normalized_amplitudes):
        if amplitude>0.5:
            dominant.append(frequency)

    return dominant

def modify_component (amplitudes, phases, k ,new_amplitude = None, new_phase = None):
    if k<0 or k>=len(amplitudes):
        raise ValueError("Component index out of range")

    amplitudes = amplitudes.copy()
    phases = phases.copy()

    if new_amplitude is not None:
        amplitudes[k]=new_amplitude

    if new_phase is not None:
        phases[k]=new_phase
    return amplitudes, phases

def remove_DC_component(signal):
    updated_signal = Signal(signal.signal_type, signal.is_periodic, signal.n)
    updated_signal.indices = signal.indices.copy()

    mean_value = sum(signal.samples) / len(signal.samples)

    for sample in signal.samples:
        updated_signal.samples.append(sample - mean_value)

    return updated_signal

def idft(amplitudes, phases):
    n = len(amplitudes)
    if n == 0:
        raise ValueError("No frequency components provided")

    if len(phases) != n:
        raise ValueError("Amplitudes and phases must have the same length")

    samples = []
    for i in range(n):
        real = 0
        for k in range(n):
            angle = 2 * math.pi * k * i / n
            real += amplitudes[k] * math.cos(angle + phases[k])
        samples.append(real / n)

    return samples

def calculate_first_derivative(signal):
    result = Signal(signal.signal_type, signal.is_periodic, signal.n - 1)
    result.indices = signal.indices[1:].copy()

    for i in range(1, signal.n):
        result.samples.append(signal.samples[i] - signal.samples[i - 1])

    return result


def calculate_second_derivative(signal):
    result = Signal(signal.signal_type, signal.is_periodic, signal.n - 2)
    result.indices = signal.indices[1:-1].copy()

    for i in range(1, signal.n - 1):
        result.samples.append(
            signal.samples[i + 1]
            - 2 * signal.samples[i]
            + signal.samples[i - 1]
        )

    return result


def moving_average(signal, window_size):
    if window_size <= 0:
        raise ValueError("Window size must be positive")

    if window_size > len(signal.samples):
        raise ValueError("Window size cannot exceed the number of samples")

    result_n = len(signal.samples) - window_size + 1

    result = Signal(
        signal.signal_type,
        signal.is_periodic,
        result_n
    )

    result.indices = signal.indices[:result_n].copy()

    for i in range(result_n):
        total = 0

        for j in range(window_size):
            total += signal.samples[i + j]

        result.samples.append(total / window_size)

    return result


def fold_signal(signal):
    result = Signal(
        signal.signal_type,
        signal.is_periodic,
        signal.n
    )

    result.indices = signal.indices.copy()
    result.samples = signal.samples[::-1].copy()

    return result


def shift_signal(signal, shift_amount):
    result = Signal(
        signal.signal_type,
        signal.is_periodic,
        signal.n
    )

    result.indices = [
        index + shift_amount
        for index in signal.indices
    ]

    result.samples = signal.samples.copy()

    return result

def shift_folded_signal(signal, shift_amount):
    folded = fold_signal(signal)
    return shift_signal(folded, shift_amount)


def remove_dc_time_domain(signal):
    if len(signal.samples) == 0:
        raise ValueError("Signal has no samples")

    _, amplitudes, phases = dft(signal, 1)

    amplitudes, phases = modify_component(amplitudes, phases, 0, new_amplitude=0)

    result = Signal(signal.signal_type, signal.is_periodic, signal.n)
    result.indices = signal.indices.copy()
    result.samples = idft(amplitudes, phases)

    return result

def convolution(signal1, signal2):
    if signal1.n == 0 or signal2.n == 0:
        raise ValueError("Signals must have at least one sample")

    result_n = signal1.n + signal2.n - 1
    result = Signal(signal1.signal_type, False, result_n)

    start_index = signal1.indices[0] + signal2.indices[0]
    result.indices = [start_index + i for i in range(result_n)]

    for n in range(result_n):
        total = 0
        for k in range(signal1.n):
            j = n - k
            if 0 <= j < signal2.n:
                total += signal1.samples[k] * signal2.samples[j]
        result.samples.append(total)

    return result


def normalized_correlation(signal1, signal2):
    if signal1.signal_type != 0 or signal2.signal_type != 0:
        raise ValueError("Correlation requires time-domain signals.")

    x = signal1.samples
    y = signal2.samples

    if len(x) == 0 or len(y) == 0:
        raise ValueError("Signals must contain samples.")

    energy1 = sum(value ** 2 for value in x)
    energy2 = sum(value ** 2 for value in y)

    denominator = math.sqrt(energy1 * energy2)

    if denominator == 0:
        raise ValueError("Cannot normalize correlation of a zero-energy signal.")

    result_samples = []

    if len(x) == len(y):
        n = len(x)

        for lag in range(n):
            total = 0

            for i in range(n):
                j = (i + lag) % n
                total += x[i] * y[j]

            result_samples.append(total / denominator)

    else:
        if not signal1.is_periodic or not signal2.is_periodic:
            raise ValueError("Signals with different lengths must be periodic.")

        lags = (
            [0]
            + list(range(-1, -len(y), -1))
            + list(range(len(x) - 1, 0, -1))
        )

        for lag in lags:
            total = 0

            for i in range(len(x)):
                j = i - lag

                if 0 <= j < len(y):
                    total += x[i] * y[j]

            result_samples.append(total / denominator)

    result = Signal(
        0,
        signal1.is_periodic and signal2.is_periodic,
        len(result_samples)
    )

    result.indices = list(range(len(result_samples)))
    result.samples = result_samples

    return result

def time_delay_analysis(signal1, signal2, sampling_period):
    if sampling_period <= 0:
        raise ValueError("Sampling period must be positive.")

    if not signal1.is_periodic or not signal2.is_periodic:
        raise ValueError("Both signals must be periodic.")

    if signal1.n != signal2.n:
        raise ValueError("Periodic signals must have the same number of samples.")

    # Compute periodic normalized cross-correlation
    correlation_signal = normalized_correlation(signal1, signal2)
    corr_samples = correlation_signal.samples

    # Find the lag index corresponding to the peak correlation magnitude
    max_corr_index = 0
    max_corr_value = abs(corr_samples[0])

    for i in range(1, len(corr_samples)):
        if abs(corr_samples[i]) > max_corr_value:
            max_corr_value = abs(corr_samples[i])
            max_corr_index = i

    # Delay = lag index * Ts
    delay = max_corr_index * sampling_period

    return delay



def choose_fir_window(stop_attenuation):
    if stop_attenuation <= 21:
        return "Rectangular", 0.9
    elif stop_attenuation <= 44:
        return "Hanning", 3.1
    elif stop_attenuation <= 53:
        return "Hamming", 3.3
    elif stop_attenuation <= 74:
        return "Blackman", 5.5
    else:
        raise ValueError("Stop attenuation must be between 0 and 74 dB.")


def calculate_fir_window(window_name, n, index):
    angle = 2 * math.pi * index / (n - 1)

    if window_name == "Rectangular":
        return 1

    elif window_name == "Hanning":
        return 0.5 - 0.5 * math.cos(angle)

    elif window_name == "Hamming":
        return 0.54 - 0.46 * math.cos(angle)

    elif window_name == "Blackman":
        return (
            0.42
            - 0.5 * math.cos(angle)
            + 0.08 * math.cos(2 * angle)
        )


def ideal_low_pass(normalized_cutoff, index):
    if index == 0:
        return 2 * normalized_cutoff

    return (
        math.sin(2 * math.pi * normalized_cutoff * index)
        / (math.pi * index)
    )


def calculate_ideal_fir(filter_type, frequencies, index):
    if filter_type == "Low pass":
        return ideal_low_pass(frequencies[0], index)

    elif filter_type == "High pass":
        if index == 0:
            return 1 - 2 * frequencies[0]

        return -ideal_low_pass(frequencies[0], index)

    elif filter_type == "Band pass":
        return (
            ideal_low_pass(frequencies[1], index)
            - ideal_low_pass(frequencies[0], index)
        )

    elif filter_type == "Band stop":
        band_pass = (
            ideal_low_pass(frequencies[1], index)
            - ideal_low_pass(frequencies[0], index)
        )

        if index == 0:
            return 1 - band_pass

        return -band_pass

    raise ValueError("Invalid filter type.")


def design_fir_filter(
    filter_type,
    sampling_frequency,
    stop_attenuation,
    transition_band,
    cutoff=None,
    f1=None,
    f2=None
):
    if sampling_frequency <= 0:
        raise ValueError("Sampling frequency must be positive.")

    if transition_band <= 0:
        raise ValueError("Transition band must be positive.")

    if stop_attenuation <= 0:
        raise ValueError("Stop attenuation must be positive.")

    window_name, window_constant = choose_fir_window(stop_attenuation)

    normalized_transition = transition_band / sampling_frequency

    n = math.ceil(window_constant / normalized_transition)

    # N must be odd
    if n % 2 == 0:
        n += 1

    half_transition = transition_band / 2

    if filter_type == "Low pass":
        if cutoff is None or not 0 < cutoff < sampling_frequency / 2:
            raise ValueError("Invalid cutoff frequency.")

        frequencies = [
            (cutoff + half_transition) / sampling_frequency
        ]

    elif filter_type == "High pass":
        if cutoff is None or not 0 < cutoff < sampling_frequency / 2:
            raise ValueError("Invalid cutoff frequency.")

        frequencies = [
            (cutoff - half_transition) / sampling_frequency
        ]

    elif filter_type == "Band pass":
        if f1 is None or f2 is None:
            raise ValueError("Enter F1 and F2.")

        if not 0 < f1 < f2 < sampling_frequency / 2:
            raise ValueError("Invalid F1 or F2 frequencies.")

        frequencies = [
            (f1 - half_transition) / sampling_frequency,
            (f2 + half_transition) / sampling_frequency
        ]

    elif filter_type == "Band stop":
        if f1 is None or f2 is None:
            raise ValueError("Enter F1 and F2.")

        if not 0 < f1 < f2 < sampling_frequency / 2:
            raise ValueError("Invalid F1 or F2 frequencies.")

        frequencies = [
            (f1 + half_transition) / sampling_frequency,
            (f2 - half_transition) / sampling_frequency
        ]

    else:
        raise ValueError("Invalid filter type.")

    if any(f <= 0 or f >= 0.5 for f in frequencies):
        raise ValueError("Adjusted frequencies must be between 0 and Fs/2.")

    middle = n // 2

    coefficients = Signal(0, False, n)
    coefficients.indices = list(range(-middle, middle + 1))

    for i in range(n):
        index = i - middle

        ideal_value = calculate_ideal_fir(
            filter_type,
            frequencies,
            index
        )

        window_value = calculate_fir_window(
            window_name,
            n,
            i
        )

        coefficients.samples.append(ideal_value * window_value)

    return coefficients, window_name


def apply_fir_filter(input_signal, coefficients):
    if input_signal.signal_type != 0:
        raise ValueError("FIR filtering requires a time-domain signal.")

    return convolution(input_signal, coefficients)
