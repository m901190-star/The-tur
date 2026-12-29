#include "InkLookAndFeel.h"

namespace pastel
{

juce::Path Ink::roughRectangle (juce::Rectangle<float> r, float wobble, int seed)
{
    juce::Random rnd (seed * 2654435761u + 17u);
    juce::Path p;

    // Walk the four edges, nudging each step off the true line.
    const float step = 7.0f;
    auto jitter = [&] { return (rnd.nextFloat() - 0.5f) * 2.0f * wobble; };

    const auto corners = std::array<juce::Point<float>, 4>
    {
        r.getTopLeft(), r.getTopRight(), r.getBottomRight(), r.getBottomLeft()
    };

    bool started = false;
    for (int e = 0; e < 4; ++e)
    {
        const auto a = corners[(size_t) e];
        const auto b = corners[(size_t) ((e + 1) % 4)];
        const float len = a.getDistanceFrom (b);
        const int   n   = juce::jmax (2, (int) (len / step));

        for (int i = 0; i <= n; ++i)
        {
            const float t = (float) i / n;
            const juce::Point<float> pt { a.x + (b.x - a.x) * t + jitter(),
                                          a.y + (b.y - a.y) * t + jitter() };
            if (! started) { p.startNewSubPath (pt); started = true; }
            else           { p.lineTo (pt); }
        }
    }
    p.closeSubPath();
    return p;
}

juce::Path Ink::brushArc (juce::Point<float> centre, float radius,
                          float startAngle, float endAngle,
                          float maxWidth, int seed)
{
    juce::Path p;
    if (std::abs (endAngle - startAngle) < 1.0e-4f)
        return p;

    juce::Random rnd (seed * 40503u + 7u);
    constexpr int steps = 48;

    std::array<juce::Point<float>, steps + 1> outer, inner;

    for (int i = 0; i <= steps; ++i)
    {
        const float t = (float) i / steps;
        const float a = startAngle + (endAngle - startAngle) * t;

        // full in the middle, tapering towards both ends
        const float taper = 0.46f + 0.54f * std::pow (std::sin (juce::MathConstants<float>::pi
                                                                * juce::jmin (1.0f, 0.10f + t * 0.90f)), 0.55f);
        const float wobble = 1.0f + 0.06f * std::sin (t * 9.3f) + (rnd.nextFloat() - 0.5f) * 0.10f;
        const float w = juce::jmax (1.1f, maxWidth * taper * wobble);

        const juce::Point<float> dir { std::cos (a), std::sin (a) };
        outer[(size_t) i] = centre + dir * (radius + w * 0.5f);
        inner[(size_t) i] = centre + dir * (radius - w * 0.5f);
    }

    p.startNewSubPath (outer[0]);
    for (int i = 1; i <= steps; ++i) p.lineTo (outer[(size_t) i]);
    for (int i = steps; i >= 0; --i) p.lineTo (inner[(size_t) i]);
    p.closeSubPath();
    return p;
}

const juce::Image& Ink::grain()
{
    static juce::Image img = []
    {
        juce::Image im (juce::Image::ARGB, 96, 96, true);
        juce::Random rnd (9182736);
        juce::Image::BitmapData data (im, juce::Image::BitmapData::writeOnly);

        for (int y = 0; y < im.getHeight(); ++y)
            for (int x = 0; x < im.getWidth(); ++x)
            {
                const float v = rnd.nextFloat();
                const juce::uint8 alpha = (juce::uint8) juce::jlimit (0, 255, (int) (v * v * 90.0f));
                data.setPixelColour (x, y, juce::Colour (0, 0, 0).withAlpha (alpha / 255.0f));
            }
        return im;
    }();
    return img;
}

void Ink::paintPaper (juce::Graphics& g, juce::Rectangle<int> area, juce::Colour base, int seed)
{
    g.setColour (base);
    g.fillRect (area);

    juce::Random rnd (seed);
    for (int i = 0; i < area.getWidth() * area.getHeight() / 26; ++i)
    {
        const int x = area.getX() + rnd.nextInt (juce::jmax (1, area.getWidth()));
        const int y = area.getY() + rnd.nextInt (juce::jmax (1, area.getHeight()));
        const float a = rnd.nextFloat();
        g.setColour (a > 0.55f ? Ink::ink.withAlpha (0.012f + a * 0.045f)
                               : juce::Colours::white.withAlpha (0.02f + a * 0.05f));
        g.fillRect (x, y, 1, 1);
    }
}

void Ink::stamp (juce::Graphics& g, juce::Rectangle<float> r, juce::Colour fill,
                 juce::Colour border, int seed, float wobble)
{
    const auto shape = roughRectangle (r.reduced (1.5f), wobble, seed);

    if (! fill.isTransparent())
    {
        g.setColour (fill);
        g.fillPath (shape);

        // uneven ink coverage
        juce::Graphics::ScopedSaveState save (g);
        g.reduceClipRegion (shape);
        g.setTiledImageFill (grain(), (int) r.getX(), (int) r.getY(),
                             fill.getPerceivedBrightness() > 0.5f ? 0.55f : 0.30f);
        g.fillRect (r);
    }

    g.setColour (border);
    g.strokePath (shape, juce::PathStrokeType (2.0f));
}

const juce::Font& Ink::titleFont (float height)
{
    static juce::Font f { juce::FontOptions {} };
    f = juce::Font (juce::FontOptions {}.withHeight (height)).boldened();
    return f;
}

const juce::Font& Ink::labelFont (float height)
{
    static juce::Font f { juce::FontOptions {} };
    f = juce::Font (juce::FontOptions {}.withHeight (height));
    return f;
}

const juce::Font& Ink::monoFont (float height)
{
    static juce::Font f { juce::FontOptions {} };
    f = juce::Font (juce::FontOptions { juce::Font::getDefaultMonospacedFontName(), height, juce::Font::plain });
    return f;
}

InkLookAndFeel::InkLookAndFeel()
{
    setColour (juce::ResizableWindow::backgroundColourId, Ink::paperEdge);
    setColour (juce::Label::textColourId,                 Ink::ink);
    setColour (juce::TooltipWindow::backgroundColourId,   Ink::ink);
    setColour (juce::TooltipWindow::textColourId,         Ink::paper);
}

} // namespace pastel
