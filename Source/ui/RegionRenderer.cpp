#include "RegionRenderer.h"
#include "../dsp/effects/EffectFactory.h"

namespace pastel
{

namespace
{
    /** The waveform over [from, to) of the peak table, as a closed outline. */
    juce::Path waveSegment (const std::vector<RegionRenderer::Peak>& peaks,
                            float x0, float x1, int from, int to,
                            float midY, float amp,
                            bool backwards = false, float yOffset = 0.0f, float scale = 1.0f)
    {
        juce::Path p;
        const int n = (int) peaks.size();
        if (n == 0 || to <= from) return p;

        from = juce::jlimit (0, n - 1, from);
        to   = juce::jlimit (1, n,     to);
        const int span = juce::jmax (1, to - from - 1);

        auto xAt = [&] (int i) { return x0 + (x1 - x0) * ((float) (i - from) / (float) span); };
        auto src = [&] (int i) { return backwards ? (from + (to - 1 - i)) : i; };

        p.startNewSubPath (xAt (from), midY + yOffset - peaks[(size_t) src (from)].top * amp * scale);
        for (int i = from + 1; i < to; ++i)
            p.lineTo (xAt (i), midY + yOffset - peaks[(size_t) src (i)].top * amp * scale);
        for (int i = to - 1; i >= from; --i)
            p.lineTo (xAt (i), midY + yOffset - peaks[(size_t) src (i)].bottom * amp * scale);
        p.closeSubPath();
        return p;
    }

    int indexForX (float x, juce::Rectangle<float> c, int n)
    {
        if (c.getWidth() <= 0.0f || n <= 1) return 0;
        return juce::jlimit (0, n - 1, (int) ((x - c.getX()) / c.getWidth() * (n - 1)));
    }

    /** Which of the five readings a given effect gets. */
    enum Reading { plain, reversed, stacked, sagging, smeared, sliced, gridded };

    Reading readingFor (int effectId)
    {
        switch (effectId)
        {
            case fxChop:                 return sliced;
            case fxStutter:              return gridded;
            case fxReverse:              return reversed;
            case fxTapeStop:             return sagging;
            case fxHarmony: case fxChoir: return stacked;
            case fxWash:    case fxThrow: return smeared;
            default:                      return plain;
        }
    }
}

void RegionRenderer::paintBareWave (juce::Graphics& g, juce::Rectangle<float> canvas,
                                    const std::vector<Peak>& peaks, float midY, float amp,
                                    const std::vector<juce::Range<float>>& covered)
{
    if (peaks.empty()) return;

    juce::Graphics::ScopedSaveState save (g);
    juce::RectangleList<int> visible { canvas.toNearestInt() };
    for (const auto& r : covered)
        visible.subtract (juce::Rectangle<float> (r.getStart(), canvas.getY(),
                                                  r.getLength(), canvas.getHeight()).toNearestInt());
    if (visible.isEmpty()) return;
    g.reduceClipRegion (visible);

    g.setColour (Theme::waveform);
    g.fillPath (waveSegment (peaks, canvas.getX(), canvas.getRight(),
                             0, (int) peaks.size(), midY, amp));
}

void RegionRenderer::paint (juce::Graphics& g, int effectId, juce::Rectangle<float> canvas,
                            float x0, float x1, const std::vector<Peak>& peaks,
                            float midY, float amp, bool selected)
{
    if (x1 <= x0 || peaks.empty()) return;

    const auto colour = EffectFactory::getColour (effectId);
    const int  n  = (int) peaks.size();
    const int  i0 = indexForX (x0, canvas, n);
    const int  i1 = juce::jmin (n, indexForX (x1, canvas, n) + 1);
    const float W = x1 - x0;
    const auto reading = readingFor (effectId);

    // Everything below runs inside scopes that pop themselves. Never call
    // g.restoreState() by hand here: it would pop the state ScopedSaveState
    // pushed, and the extra pop at the end of the scope would take away the
    // clip JUCE set around the component, letting the canvas draw over the
    // rest of the plugin.
    {
    juce::Graphics::ScopedSaveState outer (g);
    g.reduceClipRegion (canvas.toNearestInt());

    // the tint behind the voice, shaped by the effect
    if (reading == sliced)
    {
        constexpr int slices = 13;
        const float sw = W / slices, duty = 0.60f;
        juce::Path block;
        for (int s = 0; s < slices; ++s)
            block.addRectangle (x0 + s * sw, canvas.getY(), sw * duty, canvas.getHeight());

        g.setColour (colour.withAlpha (0.13f));
        g.fillPath (block);
        g.reduceClipRegion (block);
    }
    else if (reading == smeared)
    {
        const float bleed = W * 0.28f;
        juce::ColourGradient grad (colour.withAlpha (0.0f), x0 - bleed, 0.0f,
                                   colour.withAlpha (0.0f), x1 + bleed, 0.0f, false);
        grad.addColour (0.22, colour.withAlpha (0.13f));
        grad.addColour (0.78, colour.withAlpha (0.13f));
        g.setGradientFill (grad);
        g.fillRect (x0 - bleed, canvas.getY(), W + bleed * 2.0f, canvas.getHeight());
        g.reduceClipRegion (juce::Rectangle<float> (x0, canvas.getY(), W, canvas.getHeight()).toNearestInt());
    }
    else if (reading == sagging)
    {
        const float sag = canvas.getHeight() * 0.17f;
        juce::Path block;
        block.startNewSubPath (x0, canvas.getY());
        for (float t = 0.0f; t <= 1.0f; t += 0.03f)
            block.lineTo (x0 + W * t, canvas.getY() + sag * std::pow (t, 2.1f));
        block.lineTo (x1, canvas.getBottom());
        block.lineTo (x0, canvas.getBottom());
        block.closeSubPath();
        g.setColour (colour.withAlpha (0.12f));
        g.fillPath (block);
        g.reduceClipRegion (block);
    }
    else
    {
        g.setColour (colour.withAlpha (0.12f));
        g.fillRect (x0, canvas.getY(), W, canvas.getHeight());
        g.reduceClipRegion (juce::Rectangle<float> (x0, canvas.getY(), W, canvas.getHeight()).toNearestInt());
    }

    // ---- the voice, in the effect's own colour ----
    g.setColour (colour);
    switch (reading)
    {
        case reversed:
            g.fillPath (waveSegment (peaks, x0, x1, i0, i1, midY, amp, true));
            break;

        case stacked:
        {
            const float offsets[] = { -amp * 0.52f, -amp * 0.27f, 0.0f };
            const float alphas[]  = { 0.32f, 0.48f, 1.0f };
            const float scales[]  = { 0.74f, 0.86f, 1.0f };
            for (int v = 0; v < 3; ++v)
            {
                g.setColour (colour.withAlpha (alphas[v]));
                g.fillPath (waveSegment (peaks, x0, x1, i0, i1, midY, amp, false, offsets[v], scales[v]));
            }
            break;
        }

        case sagging:
        {
            // stretched in time, drooping, losing level as the tape stops
            juce::Path wave;
            const int span = juce::jmax (1, i1 - i0);
            std::vector<juce::Point<float>> tops, bots;
            for (float t = 0.0f; t <= 1.0f; t += 0.004f)
            {
                const int i = juce::jlimit (0, n - 1, i0 + (int) (std::pow (t, 0.52f) * span));
                const float droop = canvas.getHeight() * 0.17f * std::pow (t, 2.1f);
                const float a = amp * (1.0f - 0.55f * t);
                const float x = x0 + W * t;
                tops.push_back ({ x, midY + droop - peaks[(size_t) i].top * a });
                bots.push_back ({ x, midY + droop - peaks[(size_t) i].bottom * a });
            }
            if (! tops.empty())
            {
                wave.startNewSubPath (tops.front());
                for (auto& p : tops) wave.lineTo (p);
                for (auto it = bots.rbegin(); it != bots.rend(); ++it) wave.lineTo (*it);
                wave.closeSubPath();
            }
            g.fillPath (wave);
            break;
        }

        case smeared:
            g.fillPath (waveSegment (peaks, x0, x1, i0, i1, midY, amp));
            for (int s = 1; s <= 6; ++s)
            {
                juce::Graphics::ScopedSaveState save (g);
                g.addTransform (juce::AffineTransform::translation (W * 0.024f * s, 0.0f));
                g.setColour (colour.withAlpha (0.13f * (1.0f - s / 7.0f)));
                g.fillPath (waveSegment (peaks, x0, x1, i0, i1, midY, amp, false, 0.0f, 1.0f - s * 0.055f));
            }
            break;

        default:
            g.fillPath (waveSegment (peaks, x0, x1, i0, i1, midY, amp));
            break;
    }

    // ---- the marks that name the effect ----
    if (reading == gridded)
    {
        g.setColour (colour.withAlpha (0.38f));
        for (int s = 1; s < 7; ++s)
            g.fillRect (x0 + W * (s / 7.0f), canvas.getY(), 1.0f, canvas.getHeight());
    }
    if (effectId == fxReverse)
    {
        g.setColour (colour.withAlpha (0.85f));
        for (float x = x0 + 14.0f; x < x1 - 8.0f; x += 22.0f)
        {
            juce::Path c;
            c.startNewSubPath (x + 6.0f, canvas.getY() + 26.0f);
            c.lineTo (x, canvas.getY() + 32.0f);
            c.lineTo (x + 6.0f, canvas.getY() + 38.0f);
            g.strokePath (c, juce::PathStrokeType (1.6f, juce::PathStrokeType::curved,
                                                   juce::PathStrokeType::rounded));
        }
    }

    }   // the tint's clip ends here

    juce::Graphics::ScopedSaveState edges (g);
    g.reduceClipRegion (canvas.toNearestInt());

    if (reading != smeared)
    {
        g.setColour (colour.withAlpha (selected ? 1.0f : 0.8f));
        g.fillRect (x0, canvas.getY(), selected ? 2.0f : 1.0f, canvas.getHeight());
        g.fillRect (x1 - (selected ? 2.0f : 1.0f), canvas.getY(), selected ? 2.0f : 1.0f, canvas.getHeight());
    }
    if (selected)
    {
        // grab handles, the way a Logic region shows it can be resized
        g.setColour (colour);
        for (float hx : { x0, x1 - 5.0f })
            g.fillRoundedRectangle (hx, midY - 13.0f, 5.0f, 26.0f, 2.5f);
    }
}

void RegionRenderer::paintTag (juce::Graphics& g, int effectId, juce::Rectangle<float> canvas,
                               float x0, float x1)
{
    const auto& info = EffectFactory::getInfo (effectId);
    const auto colour = EffectFactory::getColour (effectId);

    g.setFont (Theme::text (9.5f, true));
    const float textW = (float) g.getCurrentFont().getStringWidth (info.name);
    const float w = textW + 20.0f;

    if (x1 - x0 < w + 6.0f)
    {
        // too narrow for the name: leave the dot, so the region is still
        // identified by its colour rather than carrying nothing at all
        if (x1 - x0 < 14.0f) return;
        g.setColour (colour);
        g.fillEllipse (x0 + 5.0f, canvas.getBottom() - 19.0f, 6.0f, 6.0f);
        return;
    }

    const juce::Rectangle<float> tag { x0 + 5.0f, canvas.getBottom() - 24.0f, w, 17.0f };
    g.setColour (colour.withAlpha (0.22f));
    g.fillRoundedRectangle (tag, 8.5f);

    g.setColour (colour);
    g.fillEllipse (tag.getX() + 5.0f, tag.getCentreY() - 3.0f, 6.0f, 6.0f);
    g.drawText (info.name, tag.withTrimmedLeft (14.0f), juce::Justification::centredLeft, false);
}

void RegionRenderer::paintPreview (juce::Graphics& g, int effectId, juce::Rectangle<float> r)
{
    // a short synthetic take, so every preview is directly comparable
    static const std::vector<Peak> sample = []
    {
        std::vector<Peak> p (120);
        for (int i = 0; i < 120; ++i)
        {
            const float t = i / 120.0f;
            float e = std::pow (std::abs (std::sin (t * 9.0f + 0.4f)), 1.8f) * 0.8f + 0.12f;
            e *= 0.55f + 0.45f * std::sin (t * 3.0f + 1.0f);
            p[(size_t) i] = { e, -e * 0.92f };
        }
        return p;
    }();

    juce::Graphics::ScopedSaveState save (g);
    g.reduceClipRegion (r.toNearestInt());
    paint (g, effectId, r, r.getX(), r.getRight(), sample,
           r.getCentreY(), r.getHeight() * 0.42f, false);
}

} // namespace pastel
