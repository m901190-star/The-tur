#pragma once
#include "Widgets.h"
#include "../PluginProcessor.h"

namespace pastel
{

/** Capture, clearing, and the read-out of what the host is doing. */
class TransportBar : public juce::Component,
                     private juce::Timer
{
public:
    explicit TransportBar (PastelProcessor&);

    void paint (juce::Graphics&) override;
    void resized() override;

    std::function<void()> onRegionsCleared;

private:
    void timerCallback() override;

    PastelProcessor& processor;

    FlatButton capture { "Capture", FlatButton::record };
    FlatButton clearTake { "Clear take" };
    FlatButton clearAll  { "Clear all" };

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (TransportBar)
};

} // namespace pastel
