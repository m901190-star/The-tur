#include "TransportBar.h"

namespace pastel
{

TransportBar::TransportBar (PastelProcessor& p) : processor (p)
{
    capture.setLeadingDot (true);
    capture.setClickingTogglesState (true);
    capture.setToggleState (processor.isCapturing(), juce::dontSendNotification);
    capture.onClick = [this]
    {
        processor.setCapturing (capture.getToggleState());
        capture.setStyle (capture.getToggleState() ? InkButton::accent : InkButton::outline);
    };
    capture.setStyle (processor.isCapturing() ? InkButton::accent : InkButton::outline);

    clearTake.onClick = [this] { processor.clearCapture(); if (onCleared) onCleared(); };
    clearAll.onClick  = [this]
    {
        processor.getRegions().clear();
        processor.setSelectedRegion (0);
        if (onCleared) onCleared();
    };

    addAndMakeVisible (capture);
    addAndMakeVisible (clearTake);
    addAndMakeVisible (clearAll);

    startTimerHz (8);
}

void TransportBar::timerCallback() { repaint(); }

void TransportBar::paint (juce::Graphics& g)
{
    Ink::paintPaper (g, getLocalBounds(), Ink::paperEdge, 313);

    auto text = getLocalBounds().reduced (14, 0).withTrimmedLeft (330);

    g.setColour (Ink::ink.withAlpha (0.62f));
    g.setFont (Ink::monoFont (10.5f));

    const juce::String state = processor.isPlaying() ? "TRANSPORT ROLLING" : "TRANSPORT STOPPED";
    g.drawText (state + "   ·   " + juce::String (processor.getBpm(), 1) + " BPM"
                      + "   ·   " + juce::String ((int) (processor.getWindowPpq() / 4.0)) + " BAR WINDOW"
                      + "   ·   " + juce::String ((int) processor.getRegions().getAll().size()) + " REGIONS",
                text, juce::Justification::centredLeft, false);
}

void TransportBar::resized()
{
    auto area = getLocalBounds().reduced (14, 9);
    capture.setBounds (area.removeFromLeft (112));
    area.removeFromLeft (8);
    clearTake.setBounds (area.removeFromLeft (104));
    area.removeFromLeft (8);
    clearAll.setBounds (area.removeFromLeft (96));
}

} // namespace pastel
