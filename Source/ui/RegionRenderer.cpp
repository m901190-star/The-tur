#include "RegionRenderer.h"
#include "../dsp/effects/EffectFactory.h"

namespace pastel
{

namespace
{
    /** Build a waveform outline over [a, b) of the peak table. */
    juce::Path waveSegment (const std::vector<RegionRenderer::Peak>& peaks,
                            juce::Rectangle<float> canvas,
                            int from, int to, float midY, float amp,
                            bool backwards = false,
                            float yOffset = 0.0f, float scale = 1.0f)
    {
        juce::Path p;
        const int n = (int) peaks.size();
        if (n == 0 || to <= from) return p;

        from = juce::jlimit (0, n - 1, from);
        to   = juce::jlimit (1, n,     to);

        auto xAt = [&] (int i) { return canvas.getX() + canvas.getWidth() * ((float) i / (float) (n - 1)); };
        auto src = [&] (int i) { return backwards ? (from + (to - 1 - i)) : i; };

        p.startNewSubPath (xAt (from), midY + yOffset - peaks[(size_t) src (from)].top * amp * scale);
        for (int i = from + 1; i < to; ++i)
            p.lineTo (xAt (i), midY + yOffset - peaks[(size_t) src (i)].top * amp * scale);
        for (int i = to - 1; i >= from; --i)
            p.lineTo (xAt (i), midY + yOffset - peaks[(size_t) src (i)].bottom * amp * scale);
        p.closeSubPath();
        return p;
    }

    int indexForX (float x, juce::Rectangle<float> canvas, int n)
    {
        if (canvas.getWidth() <= 0.0f || n <= 1) return 0;
        return juce::jlimit (0, n - 1, (int) ((x - canvas.getX()) / canvas.getWidth() * (n - 1)));
    }
}

void RegionRenderer::paint (juce::Graphics& g, int effectId,
                            juce::Rectangle<float> canvas,
                            float x0, float x1,
                            const std::vector<Peak>& peaks,
                            float midY, float amp, bool selected)
{
    if (x1 <= x0 || peaks.empty()) return;

    const auto colour = EffectFactory::getColour (effectId);
    const int  n  = (int) peaks.size();
    const int  i0 = indexForX (x0, canvas, n);
    const int  i1 = indexForX (x1, canvas, n) + 1;
    const float W = x1 - x0;

    juce::Graphics::ScopedSaveState outer (g);
    g.reduceClipRegion (canvas.toNearestInt());

    switch (effectId)
    {
        // ---- cut into slices, the waveform cut with it ----
        case fxChop:
        {
            constexpr int slices = 13;
            const float sw = W / slices, duty = 0.62f;

            juce::Path block;
            for (int s = 0; s < slices; ++s)
                block.addRectangle (x0 + s * sw, canvas.getY(), sw * duty, canvas.getHeight());

            g.setColour (colour.withAlpha (0.42f));
            g.fillPath (block);

            // the voice survives only inside the slices
            {
                juce::Graphics::ScopedSaveState save (g);
                g.reduceClipRegion (block);
                g.setColour (Ink::ink.withAlpha (0.82f));
                g.fillPath (waveSegment (peaks, canvas, i0, i1, midY, amp));
            }
            // a thin line where it was cut away
            g.setColour (Ink::ink.withAlpha (0.30f));
            for (int s = 0; s < slices; ++s)
                g.fillRect (x0 + s * sw + sw * duty, midY - 0.6f, sw * (1.0f - duty), 1.2f);
            break;
        }

        // ---- sampled backwards, with chevrons pointing home ----
        case fxReverse:
        {
            g.setColour (colour.withAlpha (0.38f));
            g.fillRect (x0, canvas.getY(), W, canvas.getHeight());

            g.setColour (Ink::ink.withAlpha (0.80f));
            g.fillPath (waveSegment (peaks, canvas, i0, i1, midY, amp, true));

            g.setColour (colour.darker (0.5f).withAlpha (0.85f));
            const float cy = canvas.getY() + canvas.getHeight() * 0.11f;
            for (float x = x0 + 14.0f; x < x1 - 8.0f; x += 24.0f)
            {
                juce::Path c;
                c.startNewSubPath (x + 7.0f, cy - 6.0f);
                c.lineTo (x, cy);
                c.lineTo (x + 7.0f, cy + 6.0f);
                g.strokePath (c, juce::PathStrokeType (2.2f));
            }
            break;
        }

        // ---- the whole block sags and stretches as it slows ----
        case fxTapeStop:
        {
            const float sag = canvas.getHeight() * 0.105f;

            juce::Path block;
            block.startNewSubPath (x0, canvas.getY());
            for (float t = 0.0f; t <= 1.0f; t += 0.04f)
                block.lineTo (x0 + W * t, canvas.getY() + sag * std::pow (t, 1.9f));
            block.lineTo (x1, canvas.getBottom());
            block.lineTo (x0, canvas.getBottom());
            block.closeSubPath();

            g.setColour (colour.withAlpha (0.40f));
            g.fillPath (block);

            // time-stretched, drooping, fading waveform
            juce::Path wave;
            const int steps = juce::jmax (2, i1 - i0);
            auto sample = [&] (float t)
            {
                const float stretched = std::pow (t, 0.52f);
                return peaks[(size_t) juce::jlimit (0, n - 1, i0 + (int) (stretched * steps))];
            };

            std::vector<juce::Point<float>> tops, bots;
            for (float t = 0.0f; t <= 1.0f; t += 0.006f)
            {
                const auto  pk    = sample (t);
                const float droop = sag * std::pow (t, 1.9f);
                const float a     = amp * (1.0f - 0.55f * t);
                const float x     = x0 + W * t;
                tops.push_back  ({ x, midY + droop - pk.top * a });
                bots.push_back  ({ x, midY + droop - pk.bottom * a });
            }
            if (! tops.empty())
            {
                wave.startNewSubPath (tops.front());
                for (auto& pt : tops) wave.lineTo (pt);
                for (auto it = bots.rbegin(); it != bots.rend(); ++it) wave.lineTo (*it);
                wave.closeSubPath();
            }
            g.setColour (Ink::ink.withAlpha (0.80f));
            g.fillPath (wave);
            break;
        }

        // ---- stacked ghost copies above the lead ----
        case fxHarmony:
        {
            g.setColour (colour.withAlpha (0.30f));
            g.fillRect (x0, canvas.getY(), W, canvas.getHeight());

            const float offsets[] = { 0.0f, -canvas.getHeight() * 0.098f, -canvas.getHeight() * 0.182f };
            const float alphas[]  = { 0.44f, 0.29f, 0.19f };
            for (int v = 2; v >= 0; --v)
            {
                g.setColour (Ink::ink.withAlpha (alphas[v]));
                g.fillPath (waveSegment (peaks, canvas, i0, i1, midY, amp, false, offsets[v], 1.0f - 0.08f * v));
            }
            g.setColour (Ink::ink.withAlpha (0.62f));
            g.fillPath (waveSegment (peaks, canvas, i0, i1, midY, amp));
            break;
        }

        // ---- no edges at all: the colour bleeds past both sides ----
        case fxWash:
        {
            const float bleed = W * 0.34f;
            juce::ColourGradient grad (colour.withAlpha (0.0f), x0 - bleed, 0.0f,
                                       colour.withAlpha (0.0f), x1 + bleed, 0.0f, false);
            grad.addColour (0.22, colour.withAlpha (0.34f));
            grad.addColour (0.78, colour.withAlpha (0.34f));
            g.setGradientFill (grad);
            g.fillRect (x0 - bleed, canvas.getY(), W + bleed * 2.0f, canvas.getHeight());

            g.setColour (Ink::ink.withAlpha (0.74f));
            g.fillPath (waveSegment (peaks, canvas, i0, i1, midY, amp));

            // the tail smears to the right and thins out
            for (int s = 1; s <= 7; ++s)
            {
                const float dx = s * W * 0.03f;
                g.setColour (Ink::ink.withAlpha (0.11f * (1.0f - s / 8.0f)));
                juce::Graphics::ScopedSaveState save (g);
                g.addTransform (juce::AffineTransform::translation (dx, 0.0f));
                g.fillPath (waveSegment (peaks, canvas, i0, i1, midY, amp, false, 0.0f, 1.0f - s * 0.06f));
            }
            break;
        }

        // ---- repeated slices, each a step quieter ----
        case fxStutter:
        default:
        {
            constexpr int reps = 7;
            const float rw = W / reps;
            const int   src0 = i0, src1 = juce::jmin (i1, i0 + (i1 - i0) / reps);

            g.setColour (colour.withAlpha (0.34f));
            g.fillRect (x0, canvas.getY(), W, canvas.getHeight());

            for (int r = 0; r < reps; ++r)
            {
                juce::Graphics::ScopedSaveState save (g);
                g.reduceClipRegion (juce::Rectangle<float> (x0 + r * rw, canvas.getY(),
                                                            rw * 0.94f, canvas.getHeight()).toNearestInt());
                g.addTransform (juce::AffineTransform::translation (x0 + r * rw
                                  - (canvas.getX() + canvas.getWidth() * ((float) src0 / (float) (n - 1))), 0.0f));
                g.setColour (Ink::ink.withAlpha (0.80f - r * 0.085f));
                g.fillPath (waveSegment (peaks, canvas, src0, src1, midY, amp, false, 0.0f,
                                         1.0f - r * 0.07f));
            }
            // the grid the repeats land on
            g.setColour (colour.darker (0.4f).withAlpha (0.55f));
            for (int r = 1; r < reps; ++r)
                g.fillRect (x0 + r * rw - 0.6f, canvas.getY(), 1.2f, canvas.getHeight());
            break;
        }
    }

    if (selected)
    {
        // a pencil mark round the chosen region, not a heavy box
        const auto mark = Ink::roughRectangle ({ x0, canvas.getY() + 1.0f, W, canvas.getHeight() - 2.0f },
                                               1.2f, (int) (x0 * 7.0f) | 1);
        g.setColour (Ink::ink.withAlpha (0.55f));
        g.strokePath (mark, juce::PathStrokeType (1.4f));
        g.setColour (colour.darker (0.55f));
        g.fillRect (x0, canvas.getY(), 2.5f, canvas.getHeight());
        g.fillRect (x1 - 2.5f, canvas.getY(), 2.5f, canvas.getHeight());
    }
}

void RegionRenderer::paintBareWave (juce::Graphics& g, juce::Rectangle<float> canvas,
                                    const std::vector<Peak>& peaks, float midY, float amp,
                                    const std::vector<juce::Range<float>>& covered)
{
    if (peaks.empty()) return;

    juce::Graphics::ScopedSaveState save (g);
    g.reduceClipRegion (canvas.toNearestInt());

    // mask out everything a region already painted
    juce::RectangleList<int> visible { canvas.toNearestInt() };
    for (const auto& r : covered)
        visible.subtract (juce::Rectangle<float> (r.getStart(), canvas.getY(),
                                                  r.getLength(), canvas.getHeight()).toNearestInt());
    if (visible.isEmpty()) return;
    g.reduceClipRegion (visible);

    g.setColour (Ink::ink.withAlpha (0.80f));
    g.fillPath (waveSegment (peaks, canvas, 0, (int) peaks.size(), midY, amp));
}

void RegionRenderer::paintTag (juce::Graphics& g, int effectId, juce::Rectangle<float> canvas,
                               float x0, float x1, bool selected)
{
    const auto& info = EffectFactory::getInfo (effectId);
    const auto  name = juce::String (info.name).toUpperCase();

    g.setFont (Ink::monoFont (10.0f));
    const float textW = (float) g.getCurrentFont().getStringWidth (name);
    const float w = juce::jmin (x1 - x0, textW + 24.0f);
    if (w < 26.0f) return;

    juce::Rectangle<float> tag { x0 + 3.0f, canvas.getBottom() - 21.0f, w, 17.0f };

    g.setColour (Ink::ink);
    g.fillRect (tag);
    g.setColour (Ink::paper);
    g.drawText (name, tag.withTrimmedRight (12.0f).withTrimmedLeft (5.0f),
                juce::Justification::centredLeft, false);

    g.setColour (EffectFactory::getColour (effectId));
    g.fillRect (tag.removeFromRight (9.0f).reduced (1.5f));

    juce::ignoreUnused (selected);
}

} // namespace pastel
