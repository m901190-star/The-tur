#pragma once
#include "Theme.h"

namespace pastel
{

/** A flat rounded button, the way Logic's own transport reads. */
class FlatButton : public juce::Button
{
public:
    enum Style { normal, active, record };

    FlatButton (const juce::String& text, Style = normal);

    void setStyle (Style s) { style = s; repaint(); }
    void setDot (bool b)    { dot = b;   repaint(); }

    void paintButton (juce::Graphics&, bool highlighted, bool down) override;

private:
    Style style;
    bool  dot = false;
};

/** A ring knob: a thin arc in the effect's colour, the value read out
    underneath it rather than inside, so the pointer never crosses the text. */
class RingKnob : public juce::Slider
{
public:
    explicit RingKnob (const juce::String& label);

    void setTint (juce::Colour c)         { tint = c; repaint(); }
    void setLabel (const juce::String& l) { label = l; repaint(); }
    std::function<juce::String (double)> formatValue;

    void paint (juce::Graphics&) override;

private:
    juce::String label;
    juce::Colour tint { Theme::accent };
};

} // namespace pastel
