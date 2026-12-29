#include "CaptureBuffer.h"

namespace pastel
{

void CaptureBuffer::prepare (double sampleRate, int numChannels, double bars, double beatsPerBar)
{
    const juce::ScopedLock sl (lock);
    sr = sampleRate > 0.0 ? sampleRate : 44100.0;
    windowInPpq = juce::jmax (1.0, bars * beatsPerBar);

    // Enough room for the whole window at a very slow tempo, so a tempo
    // change mid-session never runs us off the end of the allocation.
    const double slowestBpm = 40.0;
    const int maxSamples = (int) std::ceil (windowInPpq * (60.0 / slowestBpm) * sr) + 8;

    buffer.setSize (juce::jmax (1, numChannels), maxSamples, false, true, true);
    buffer.clear();
    written.store (false);
}

void CaptureBuffer::setWindowBars (double bars, double beatsPerBar)
{
    const juce::ScopedLock sl (lock);
    windowInPpq = juce::jmax (1.0, bars * beatsPerBar);
}

void CaptureBuffer::clear()
{
    const juce::ScopedLock sl (lock);
    buffer.clear();
    written.store (false);
}

int CaptureBuffer::wrapIndex (double ppq) const noexcept
{
    double w = std::fmod (ppq, windowInPpq);
    if (w < 0.0) w += windowInPpq;

    const int n = buffer.getNumSamples();
    if (n <= 0) return 0;

    int i = (int) ppqToSamples (w);
    i %= n;
    if (i < 0) i += n;
    return i;
}

void CaptureBuffer::write (const juce::AudioBuffer<float>& source, int startSample, int numSamples, double ppqAtStart)
{
    const juce::ScopedTryLock sl (lock);
    if (! sl.isLocked() || buffer.getNumSamples() == 0 || numSamples <= 0)
        return;

    const double ppqPerSample = samplesToPpq (1.0);
    const int chans = juce::jmin (buffer.getNumChannels(), source.getNumChannels());

    for (int n = 0; n < numSamples; ++n)
    {
        const int dest = wrapIndex (ppqAtStart + ppqPerSample * n);
        for (int c = 0; c < chans; ++c)
            buffer.setSample (c, dest, source.getSample (c, startSample + n));
    }

    written.store (true);
}

float CaptureBuffer::read (int channel, double ppq) const noexcept
{
    const int n = buffer.getNumSamples();
    if (n == 0) return 0.0f;

    const int c = juce::jlimit (0, buffer.getNumChannels() - 1, channel);

    double w = std::fmod (ppq, windowInPpq);
    if (w < 0.0) w += windowInPpq;

    const double pos = ppqToSamples (w);
    int i0 = (int) pos;
    const float frac = (float) (pos - i0);
    i0 %= n; if (i0 < 0) i0 += n;
    const int i1 = (i0 + 1) % n;

    const float* d = buffer.getReadPointer (c);
    return d[i0] + frac * (d[i1] - d[i0]);
}

void CaptureBuffer::getEnvelope (double fromPpq, double toPpq, float* minOut, float* maxOut, int numPoints) const
{
    juce::FloatVectorOperations::clear (minOut, numPoints);
    juce::FloatVectorOperations::clear (maxOut, numPoints);

    const juce::ScopedTryLock sl (lock);
    if (! sl.isLocked() || buffer.getNumSamples() == 0 || numPoints <= 0)
        return;

    const int    chans = buffer.getNumChannels();
    const double step  = (toPpq - fromPpq) / numPoints;

    for (int p = 0; p < numPoints; ++p)
    {
        const double a = fromPpq + step * p;
        const int steps = juce::jlimit (1, 256, (int) std::abs (ppqToSamples (step)));

        float lo = 0.0f, hi = 0.0f;
        for (int s = 0; s < steps; ++s)
        {
            const double ppq = a + step * ((double) s / steps);
            float v = 0.0f;
            for (int c = 0; c < chans; ++c)
                v += read (c, ppq);
            v /= (float) juce::jmax (1, chans);

            lo = juce::jmin (lo, v);
            hi = juce::jmax (hi, v);
        }
        minOut[p] = lo;
        maxOut[p] = hi;
    }
}

} // namespace pastel
