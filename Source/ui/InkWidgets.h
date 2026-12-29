#pragma once
#include "InkLookAndFeel.h"

namespace pastel
{

/** A button that looks stamped rather than drawn: wobbly inked edge, uneven
    ink coverage, and a slight angle of its own. */
class InkButton : public juce::Button
{
public:
    enum Style { outline, solid, accent, tinted };

    InkButton (const juce::String& text, Style s = outline);

    void setTint (juce::Colour c) { tint = c; repaint(); }
    void setStyle (Style s)       { style = s; repaint(); }
    void setLeadingDot (bool b)   { leadingDot = b; repaint(); }

    void paintButton (juce::Graphics&, bool highlighted, bool down) override;

private:
    Style        style;
    juce::Colour tint { Ink::accent };
    int          seed;
    float        tilt;
    bool         leadingDot = false;
};

/** A knob whose value arc is a tapered brush stroke. */
class BrushKnob : public juce::Slider
{
public:
    BrushKnob (const juce::String& label);

    void setTint (juce::Colour c)  { tint = c; repaint(); }
    void setLabel (const juce::String& l) { label = l; repaint(); }
    /** Shown instead of the raw number, e.g. "1/16". */
    std::function<juce::String (double)> formatValue;

    void paint (juce::Graphics&) override;

private:
    juce::String label;
    juce::Colour tint { Ink::accent };
    int          seed;
};

} // namespace pastel
