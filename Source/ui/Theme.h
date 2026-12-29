#pragma once
#include <juce_gui_basics/juce_gui_basics.h>

namespace pastel
{

/** The plugin is meant to sit beside Logic's own, so it borrows their
    manners: a dark panel, one display that matters, and colour reserved
    for data. Nothing here is decoration. */
namespace Theme
{
    const juce::Colour background { 0xff1C1C1F };
    const juce::Colour panel      { 0xff242428 };
    const juce::Colour headerTop  { 0xff2A2A2F };
    const juce::Colour headerBot  { 0xff202024 };
    const juce::Colour display    { 0xff121214 };
    const juce::Colour well       { 0xff17171A };
    const juce::Colour line       { 0xff333338 };
    const juce::Colour textHi     { 0xffECECEE };
    const juce::Colour textLo     { 0xff8A8A90 };
    const juce::Colour textMid    { 0xffB9B9BF };
    const juce::Colour accent     { 0xff0A84FF };
    const juce::Colour record     { 0xffC8352C };
    const juce::Colour playhead   { 0xffFF453A };
    const juce::Colour waveform   { 0xff6E6E78 };

    juce::Font text (float height, bool semibold = false);

    /** The rounded rectangle every control in the plugin is built from. */
    void fillPanel (juce::Graphics&, juce::Rectangle<float>, juce::Colour, float radius = 5.0f);
    void outline   (juce::Graphics&, juce::Rectangle<float>, juce::Colour, float radius = 5.0f,
                    float thickness = 1.0f);
}

class PastelLookAndFeel : public juce::LookAndFeel_V4
{
public:
    PastelLookAndFeel();
};

} // namespace pastel
