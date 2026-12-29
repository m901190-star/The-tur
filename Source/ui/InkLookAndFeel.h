#pragma once
#include <juce_gui_basics/juce_gui_basics.h>

namespace pastel
{

/** Ink on paper.

    Every edge in the plugin is drawn, never stroked straight: a stamp has a
    wobbly inked border, a knob is a tapered brush stroke. The wobble is
    generated from a seed so a control looks the same on every repaint but
    different from its neighbour. */
namespace Ink
{
    const juce::Colour paper      { 0xffF6F2E9 };
    const juce::Colour paperDark  { 0xffE3DCCB };
    const juce::Colour paperEdge  { 0xffEFE9DC };
    const juce::Colour ink        { 0xff1A1714 };
    const juce::Colour inkSoft    { 0x991A1714 };
    const juce::Colour inkFaint   { 0x331A1714 };
    const juce::Colour accent     { 0xffC8384F };

    /** A rectangle whose edges were printed by hand. */
    juce::Path roughRectangle (juce::Rectangle<float> r, float wobble, int seed);

    /** A brush stroke following an arc: thin at both ends, full in the body. */
    juce::Path brushArc (juce::Point<float> centre, float radius,
                         float startAngle, float endAngle,
                         float maxWidth, int seed);

    /** Tileable ink speckle, used to break up flat fills. */
    const juce::Image& grain();

    /** Lay paper fibre over an area. */
    void paintPaper (juce::Graphics&, juce::Rectangle<int>, juce::Colour base, int seed);

    /** Stamp a filled, bordered shape with uneven ink coverage. */
    void stamp (juce::Graphics&, juce::Rectangle<float>, juce::Colour fill,
                juce::Colour border, int seed, float wobble = 1.6f);

    const juce::Font& titleFont (float height);
    const juce::Font& labelFont (float height);
    const juce::Font& monoFont  (float height);
}

class InkLookAndFeel : public juce::LookAndFeel_V4
{
public:
    InkLookAndFeel();
};

} // namespace pastel
