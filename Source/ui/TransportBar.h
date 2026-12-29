#pragma once
#include "InkWidgets.h"
#include "../PluginProcessor.h"

namespace pastel
{

/** Capture / clear, and the running state of the host transport. */
class TransportBar : public juce::Component,
                     private juce::Timer
{
public:
    explicit TransportBar (PastelProcessor&);

    void paint (juce::Graphics&) override;
    void resized() override;

    std::function<void()> onCleared;

private:
    void timerCallback() override;

    PastelProcessor& processor;

    InkButton capture  { "Capture", InkButton::accent };
    InkButton clearTake{ "Clear take" };
    InkButton clearAll { "Clear all" };

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (TransportBar)
};

} // namespace pastel
