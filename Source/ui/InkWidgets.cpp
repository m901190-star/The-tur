#include "InkWidgets.h"

namespace pastel
{

InkButton::InkButton (const juce::String& text, Style s)
    : juce::Button (text), style (s)
{
    seed = text.hashCode() | 1;
    juce::Random rnd (seed);
    tilt = (rnd.nextFloat() - 0.5f) * 0.022f;        // radians: under a degree
}

void InkButton::paintButton (juce::Graphics& g, bool highlighted, bool down)
{
    auto area = getLocalBounds().toFloat().reduced (1.0f);

    juce::Colour fill, border, text;
    switch (style)
    {
        case solid:  fill = Ink::ink;              border = Ink::ink;  text = Ink::paper; break;
        case accent: fill = Ink::accent;           border = Ink::accent.darker (0.5f); text = Ink::paper; break;
        case tinted: fill = tint;                  border = Ink::ink;  text = Ink::ink;   break;
        default:     fill = juce::Colours::transparentBlack; border = Ink::ink; text = Ink::ink; break;
    }

    if (down)         { fill = fill.isTransparent() ? Ink::ink.withAlpha (0.14f) : fill.darker (0.18f); }
    else if (highlighted) { fill = fill.isTransparent() ? Ink::ink.withAlpha (0.06f) : fill.brighter (0.05f); }

    juce::Graphics::ScopedSaveState save (g);
    g.addTransform (juce::AffineTransform::rotation (tilt, area.getCentreX(), area.getCentreY()));

    Ink::stamp (g, area, fill, border, seed, down ? 2.3f : 1.6f);

    auto textArea = area;
    if (leadingDot)
    {
        auto dot = textArea.removeFromLeft (area.getHeight() * 0.55f).withSizeKeepingCentre (8.0f, 8.0f);
        g.setColour (text);
        g.fillEllipse (dot);
    }

    g.setColour (text);
    g.setFont (Ink::titleFont (juce::jlimit (10.0f, 15.0f, area.getHeight() * 0.42f)));
    g.drawText (getButtonText(), textArea, juce::Justification::centred, false);
}

BrushKnob::BrushKnob (const juce::String& l)
    : juce::Slider (juce::Slider::RotaryVerticalDrag, juce::Slider::NoTextBox), label (l)
{
    seed = l.hashCode() | 3;
    setRange (0.0, 1.0, 0.0);
    setVelocityBasedMode (true);
    setVelocityModeParameters (0.7, 1, 0.09, false);
}

void BrushKnob::paint (juce::Graphics& g)
{
    auto area = getLocalBounds().toFloat();
    const float valueH = 15.0f, labelH = 13.0f;
    auto dial = area.removeFromTop (juce::jmax (10.0f, area.getHeight() - valueH - labelH));

    const float radius = juce::jmin (dial.getWidth(), dial.getHeight()) * 0.40f;
    const auto  centre = dial.getCentre();

    constexpr float start = -3.752f;                     // -215 degrees
    constexpr float sweep =  4.363f;                     //  250 degrees
    const float frac = (float) valueToProportionOfLength (getValue());
    const float end  = start + sweep * juce::jlimit (0.0f, 1.0f, frac);

    // the empty track, then the painted stroke on top
    g.setColour (Ink::ink.withAlpha (0.13f));
    g.fillPath (Ink::brushArc (centre, radius, start, start + sweep, 4.6f, seed));

    if (frac > 0.012f)
    {
        g.setColour (tint);
        g.fillPath (Ink::brushArc (centre, radius, start, end, 7.4f, seed + 1));

        // dry-brush flecks trailing the stroke
        juce::Random rnd (seed * 131 + (int) (frac * 997.0f));
        for (int i = 0; i < 5; ++i)
        {
            const float t = 0.55f + rnd.nextFloat() * 0.45f;
            const float a = start + (end - start) * t;
            const float r = radius + (rnd.nextFloat() - 0.5f) * 9.0f;
            const float s = 0.9f + rnd.nextFloat() * 1.5f;
            g.setColour (tint.withAlpha (0.3f + rnd.nextFloat() * 0.45f));
            g.fillEllipse (centre.x + std::cos (a) * r - s * 0.5f,
                           centre.y + std::sin (a) * r - s * 0.5f, s, s);
        }
    }

    // pointer
    g.setColour (Ink::ink);
    g.drawLine (centre.x + std::cos (end) * radius * 0.18f,
                centre.y + std::sin (end) * radius * 0.18f,
                centre.x + std::cos (end) * radius * 0.66f,
                centre.y + std::sin (end) * radius * 0.66f, 3.2f);

    auto valueArea = area.removeFromTop (valueH);
    g.setColour (Ink::ink);
    g.setFont (Ink::titleFont (13.0f));
    g.drawText (formatValue ? formatValue (getValue()) : juce::String ((int) (frac * 100.0f)) + "%",
                valueArea, juce::Justification::centred, false);

    g.setColour (Ink::ink.withAlpha (0.62f));
    g.setFont (Ink::labelFont (11.0f));
    g.drawText (label, area, juce::Justification::centred, false);
}

} // namespace pastel
