#include "PluginProcessor.h"
#include "PluginEditor.h"

namespace pastel
{

PastelProcessor::PastelProcessor()
    : AudioProcessor (BusesProperties()
                        .withInput  ("Input",  juce::AudioChannelSet::stereo(), true)
                        .withOutput ("Output", juce::AudioChannelSet::stereo(), true))
{
}

bool PastelProcessor::isBusesLayoutSupported (const BusesLayout& layouts) const
{
    const auto& out = layouts.getMainOutputChannelSet();
    if (out != juce::AudioChannelSet::mono() && out != juce::AudioChannelSet::stereo())
        return false;
    return layouts.getMainInputChannelSet() == out;
}

void PastelProcessor::prepareToPlay (double sampleRate, int samplesPerBlock)
{
    const int chans = juce::jmax (getTotalNumInputChannels(), getTotalNumOutputChannels(), 2);
    capture.prepare (sampleRate, chans, windowBars, beatsPerBar);
    engine.prepare (sampleRate, chans, samplesPerBlock);
}

void PastelProcessor::clearCapture()
{
    capture.clear();
}

void PastelProcessor::processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer&)
{
    juce::ScopedNoDenormals noDenormals;

    for (int c = getTotalNumInputChannels(); c < getTotalNumOutputChannels(); ++c)
        buffer.clear (c, 0, buffer.getNumSamples());

    // ---- where are we on the host grid? ----
    double ppqAtStart = playheadPpq.load();
    double tempo      = bpm.load();
    bool   rolling    = false;

    if (auto* ph = getPlayHead())
    {
        if (auto pos = ph->getPosition())
        {
            if (auto t = pos->getBpm())        tempo = *t;
            if (auto p = pos->getPpqPosition()) ppqAtStart = *p;
            rolling = pos->getIsPlaying();

            if (auto sig = pos->getTimeSignature())
                beatsPerBar = sig->numerator * (4.0 / juce::jmax (1, sig->denominator));
        }
    }

    // a host can report a nonsense tempo, and auval does; everything
    // downstream divides by it, so clamp before anything sees it
    if (! (tempo > 1.0 && tempo < 1000.0))
        tempo = 120.0;

    bpm.store (tempo);
    capture.setTempo (tempo);
    transportRunning.store (rolling);
    playheadPpq.store (ppqAtStart);

    const double sr = getSampleRate() > 0.0 ? getSampleRate() : 44100.0;
    const double ppqPerSample = tempo / (60.0 * sr);

    // ---- fill the capture window with what came in ----
    if (capturing.load() && rolling)
        capture.write (buffer, 0, buffer.getNumSamples(), ppqAtStart);

    // ---- paint ----
    if (rolling)
        engine.process (buffer, capture, regions.getSnapshot(),
                        ppqAtStart, ppqPerSample, tempo);
}

juce::AudioProcessorEditor* PastelProcessor::createEditor()
{
    return new PastelEditor (*this);
}

void PastelProcessor::getStateInformation (juce::MemoryBlock& destData)
{
    juce::ValueTree state { "PastelState" };
    state.setProperty ("version", 1, nullptr);
    state.setProperty ("selectedEffect", selectedEffect.load(), nullptr);
    state.setProperty ("capturing", capturing.load(), nullptr);
    state.appendChild (regions.toValueTree(), nullptr);

    juce::MemoryOutputStream stream (destData, false);
    state.writeToStream (stream);
}

void PastelProcessor::setStateInformation (const void* data, int sizeInBytes)
{
    auto state = juce::ValueTree::readFromData (data, (size_t) sizeInBytes);
    if (! state.isValid() || ! state.hasType ("PastelState"))
        return;

    selectedEffect.store ((int) state.getProperty ("selectedEffect", 0));
    capturing.store ((bool) state.getProperty ("capturing", true));
    regions.fromValueTree (state.getChildWithName ("regions"));
}

} // namespace pastel

juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter()
{
    return new pastel::PastelProcessor();
}
