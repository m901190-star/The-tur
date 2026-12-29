#pragma once
#include <juce_audio_basics/juce_audio_basics.h>
#include <atomic>

namespace pastel
{

/** A bar-locked ring buffer of what came through the plugin.

    Audio is addressed in quarter notes (ppq) rather than samples, so the
    painted regions, the drawing and the effects all speak one language and
    stay put when the host tempo changes. The window wraps: ppq 0 and ppq
    windowPpq() are the same slot. */
class CaptureBuffer
{
public:
    void prepare (double sampleRate, int numChannels, double bars, double beatsPerBar);

    /** Host tempo. Needed to turn ppq into samples. */
    void setTempo (double bpm) noexcept { tempo.store (bpm > 0.0 ? bpm : 120.0); }
    double getTempo() const noexcept { return tempo.load(); }

    void setWindowBars (double bars, double beatsPerBar);
    double windowPpq() const noexcept { return windowInPpq; }

    void clear();

    /** Append one block, treating ppqAtStart as the position of its first sample. */
    void write (const juce::AudioBuffer<float>& source, int startSample, int numSamples, double ppqAtStart);

    /** Linearly interpolated read. Out-of-window positions wrap. */
    float read (int channel, double ppq) const noexcept;

    /** Peak envelope for drawing: fills minOut/maxOut with numPoints pairs
        covering [fromPpq, toPpq). Safe to call from the message thread. */
    void getEnvelope (double fromPpq, double toPpq, float* minOut, float* maxOut, int numPoints) const;

    bool hasContent() const noexcept { return written.load(); }
    void setWritten (bool b) noexcept { written.store (b); }

    double ppqToSamples (double ppq) const noexcept { return ppq * (60.0 / tempo.load()) * sr; }
    double samplesToPpq (double samples) const noexcept { return samples / ((60.0 / tempo.load()) * sr); }

private:
    int wrapIndex (double ppq) const noexcept;

    juce::AudioBuffer<float> buffer;
    double sr          = 44100.0;
    double windowInPpq = 64.0;          // 16 bars of 4/4
    std::atomic<double> tempo { 120.0 };
    std::atomic<bool>   written { false };
    juce::CriticalSection lock;
};

} // namespace pastel
