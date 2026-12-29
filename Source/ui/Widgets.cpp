#include "Widgets.h"

namespace pastel
{

FlatButton::FlatButton (const juce::String& t, Style s) : juce::Button (t), style (s) {}

void FlatButton::paintButton (juce::Graphics& g, bool highlighted, bool down)
{
    auto r = getLocalBounds().toFloat();

    juce::Colour fill, textColour;
    switch (style)
    {
        case record: fill = Theme::record;            textColour = juce::Colours::white; break;
        case active: fill = juce::Colour (0xff343A44); textColour = Theme::accent;        break;
        default:     fill = juce::Colour (0xff2A2A2F); textColour = juce::Colour (0xffC8C8CE); break;
    }

    if (! isEnabled())   { fill = fill.withAlpha (0.45f); textColour = textColour.withAlpha (0.4f); }
    else if (down)       { fill = fill.darker (0.22f); }
    else if (highlighted){ fill = fill.brighter (0.10f); }

    Theme::fillPanel (g, r, fill, 4.0f);
    if (style != record)
        Theme::outline (g, r, Theme::line, 4.0f);

    auto textArea = r;
    if (dot)
    {
        auto d = textArea.removeFromLeft (r.getHeight()).withSizeKeepingCentre (8.0f, 8.0f);
        g.setColour (style == record ? juce::Colour (0xffFFD9D5) : textColour);
        g.fillEllipse (d);
    }

    g.setColour (textColour);
    g.setFont (Theme::text (juce::jlimit (9.0f, 12.0f, r.getHeight() * 0.42f), true));
    g.drawText (getButtonText(), textArea, juce::Justification::centred, false);
}

RingKnob::RingKnob (const juce::String& l)
    : juce::Slider (juce::Slider::RotaryVerticalDrag, juce::Slider::NoTextBox), label (l)
{
    setRange (0.0, 1.0, 0.0);
    setVelocityBasedMode (true);
    setVelocityModeParameters (0.7, 1, 0.09, false);
}

void RingKnob::paint (juce::Graphics& g)
{
    auto area = getLocalBounds().toFloat();
    const float valueH = 15.0f, labelH = 14.0f;
    auto dial = area.removeFromTop (juce::jmax (12.0f, area.getHeight() - valueH - labelH));

    const float radius = juce::jmin (dial.getWidth(), dial.getHeight()) * 0.44f;
    const auto  centre = dial.getCentre();

    constexpr float start = -3.752f;                 // -215 degrees
    constexpr float sweep =  4.363f;                 //  250 degrees
    const float frac = (float) valueToProportionOfLength (getValue());
    const float end  = start + sweep * juce::jlimit (0.0f, 1.0f, frac);

    const auto ringColour = isEnabled() ? tint : tint.withAlpha (0.3f);

    juce::Path track, value;
    track.addCentredArc (centre.x, centre.y, radius, radius, 0.0f, start + juce::MathConstants<float>::halfPi,
                         start + sweep + juce::MathConstants<float>::halfPi, true);
    g.setColour (juce::Colour (0xff35353C));
    g.strokePath (track, juce::PathStrokeType (3.0f, juce::PathStrokeType::curved,
                                               juce::PathStrokeType::rounded));

    if (frac > 0.004f)
    {
        value.addCentredArc (centre.x, centre.y, radius, radius, 0.0f,
                             start + juce::MathConstants<float>::halfPi,
                             end + juce::MathConstants<float>::halfPi, true);
        g.setColour (ringColour);
        g.strokePath (value, juce::PathStrokeType (3.0f, juce::PathStrokeType::curved,
                                                   juce::PathStrokeType::rounded));
    }

    g.setColour (isEnabled() ? juce::Colour (0xffD8D8DE) : Theme::textLo);
    g.drawLine (centre.x + std::cos (end) * (radius - 8.0f),
                centre.y + std::sin (end) * (radius - 8.0f),
                centre.x + std::cos (end) * (radius - 2.0f),
                centre.y + std::sin (end) * (radius - 2.0f), 2.0f);

    g.setColour (isEnabled() ? Theme::textHi : Theme::textLo);
    g.setFont (Theme::text (11.5f, true));
    g.drawText (formatValue ? formatValue (getValue())
                            : juce::String ((int) std::round (frac * 100.0f)) + "%",
                area.removeFromTop (valueH), juce::Justification::centred, false);

    g.setColour (Theme::textLo);
    g.setFont (Theme::text (10.0f));
    g.drawText (label, area, juce::Justification::centred, false);
}

} // namespace pastel
