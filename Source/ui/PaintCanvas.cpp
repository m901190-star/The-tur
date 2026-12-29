#include "PaintCanvas.h"
#include "../dsp/effects/EffectFactory.h"

namespace pastel
{

static constexpr int envelopePoints = 1400;

PaintCanvas::PaintCanvas (PastelProcessor& p) : processor (p)
{
    peaks.resize (envelopePoints);
    setMouseCursor (juce::MouseCursor::CrosshairCursor);
    startTimerHz (30);
}

juce::Rectangle<float> PaintCanvas::canvasArea() const
{
    return getLocalBounds().toFloat().reduced (1.5f);
}

float PaintCanvas::ppqToX (double ppq) const
{
    const auto a = canvasArea();
    const double w = processor.getWindowPpq();
    return a.getX() + a.getWidth() * (float) (juce::jlimit (0.0, w, ppq) / juce::jmax (1.0, w));
}

double PaintCanvas::xToPpq (float x) const
{
    const auto a = canvasArea();
    if (a.getWidth() <= 0.0f) return 0.0;
    return juce::jlimit (0.0, processor.getWindowPpq(),
                         (double) ((x - a.getX()) / a.getWidth()) * processor.getWindowPpq());
}

double PaintCanvas::snap (double ppq) const
{
    constexpr double grid = 0.25;                  // sixteenth notes
    return std::round (ppq / grid) * grid;
}

void PaintCanvas::resized() { envelopeCountdown = 0; }

void PaintCanvas::timerCallback()
{
    if (--envelopeCountdown <= 0)
    {
        refreshEnvelope();
        envelopeCountdown = 15;                    // twice a second
    }
    repaint();
}

void PaintCanvas::refreshEnvelope()
{
    const double w = processor.getWindowPpq();
    std::vector<float> lo ((size_t) envelopePoints), hi ((size_t) envelopePoints);
    processor.getCapture().getEnvelope (0.0, w, lo.data(), hi.data(), envelopePoints);

    for (int i = 0; i < envelopePoints; ++i)
        peaks[(size_t) i] = { hi[(size_t) i], lo[(size_t) i] };

    lastWindowPpq = w;
}

void PaintCanvas::paint (juce::Graphics& g)
{
    const auto area = canvasArea();
    Ink::paintPaper (g, getLocalBounds(), Ink::paper, 4242);

    const float midY = area.getCentreY();
    const float amp  = area.getHeight() * 0.33f;

    // ---- bar grid ----
    const double window = processor.getWindowPpq();
    const int bars = (int) std::ceil (window / beatsPerBar);
    g.setFont (Ink::monoFont (10.0f));
    for (int b = 0; b < bars; ++b)
    {
        const float x = ppqToX (b * beatsPerBar);
        const bool major = (b % 4) == 0;
        g.setColour (Ink::ink.withAlpha (major ? 0.26f : 0.10f));
        g.fillRect (x, area.getY(), 1.0f, major ? area.getHeight() : area.getHeight() * 0.07f);
        if (major)
        {
            g.setColour (Ink::ink.withAlpha (0.45f));
            g.drawText (juce::String (b + 1), (int) x + 4, (int) area.getY() + 3, 30, 12,
                        juce::Justification::topLeft, false);
        }
    }

    if (! processor.getCapture().hasContent() && processor.getRegions().getAll().empty())
    {
        g.setColour (Ink::ink.withAlpha (0.35f));
        g.setFont (Ink::labelFont (14.0f));
        g.drawText ("Press Capture and play the transport to record a take.",
                    area, juce::Justification::centred, false);
    }

    // ---- regions ----
    const auto& all = processor.getRegions().getAll();
    std::vector<juce::Range<float>> covered;
    covered.reserve (all.size());
    for (const auto& r : all)
        covered.push_back ({ ppqToX (r.startPpq), ppqToX (r.endPpq) });

    RegionRenderer::paintBareWave (g, area, peaks, midY, amp, covered);

    const int selected = processor.getSelectedRegion();
    for (const auto& r : all)
        RegionRenderer::paint (g, r.effectId, area, ppqToX (r.startPpq), ppqToX (r.endPpq),
                               peaks, midY, amp, r.id == selected);
    for (const auto& r : all)
        RegionRenderer::paintTag (g, r.effectId, area, ppqToX (r.startPpq), ppqToX (r.endPpq),
                                  r.id == selected);

    // ---- the stroke being painted right now ----
    if (painting)
    {
        const float a = ppqToX (juce::jmin (paintStart, paintEnd));
        const float b = ppqToX (juce::jmax (paintStart, paintEnd));
        const auto  c = EffectFactory::getColour (processor.getSelectedEffect());
        g.setColour (c.withAlpha (0.30f));
        g.fillRect (a, area.getY(), b - a, area.getHeight());
        g.setColour (c.darker (0.3f));
        g.fillRect (a, area.getY(), 2.0f, area.getHeight());
        g.fillRect (b - 2.0f, area.getY(), 2.0f, area.getHeight());
    }
    else if (hoverPpq >= 0.0)
    {
        g.setColour (Ink::ink.withAlpha (0.18f));
        g.fillRect (ppqToX (hoverPpq), area.getY(), 1.0f, area.getHeight());
    }

    // ---- playhead ----
    if (processor.isPlaying())
    {
        const double w = juce::jmax (1.0, processor.getWindowPpq());
        double pos = std::fmod (processor.getPlayheadPpq(), w);
        if (pos < 0.0) pos += w;

        const float x = ppqToX (pos);
        g.setColour (Ink::accent);
        g.fillRect (x - 1.0f, area.getY(), 2.0f, area.getHeight());

        juce::Path head;
        head.addTriangle (x - 5.0f, area.getY(), x + 5.0f, area.getY(), x, area.getY() + 8.0f);
        g.fillPath (head);
    }

    g.setColour (Ink::ink);
    g.drawRect (getLocalBounds().toFloat(), 1.5f);
}

void PaintCanvas::mouseDown (const juce::MouseEvent& e)
{
    const double ppq = xToPpq ((float) e.x);

    // clicking an existing region selects it; clicking bare paper starts a new one
    if (auto* hit = processor.getRegions().hitTest (ppq))
    {
        if (e.mods.isPopupMenu() || e.mods.isAltDown())
        {
            processor.getRegions().remove (hit->id);
            processor.setSelectedRegion (0);
        }
        else
        {
            processor.setSelectedRegion (hit->id);
            processor.setSelectedEffect (hit->effectId);
        }
        if (onSelectionChanged) onSelectionChanged();
        repaint();
        return;
    }

    painting   = true;
    paintStart = paintEnd = snap (ppq);
    repaint();
}

void PaintCanvas::mouseDrag (const juce::MouseEvent& e)
{
    if (! painting) return;
    paintEnd = snap (xToPpq ((float) e.x));
    repaint();
}

void PaintCanvas::mouseUp (const juce::MouseEvent&)
{
    if (! painting) return;
    painting = false;

    const double a = juce::jmin (paintStart, paintEnd);
    const double b = juce::jmax (paintStart, paintEnd);

    if (b - a >= 0.125)                              // ignore an accidental click
    {
        const int fx = processor.getSelectedEffect();
        const int id = processor.getRegions().add (fx, a, b);

        const auto& info = EffectFactory::getInfo (fx);
        for (int i = 0; i < numRegionParams; ++i)
            processor.getRegions().setParam (id, i, info.defaults[(size_t) i]);

        processor.setSelectedRegion (id);
        if (onSelectionChanged) onSelectionChanged();
    }
    repaint();
}

void PaintCanvas::mouseMove (const juce::MouseEvent& e)
{
    hoverPpq = snap (xToPpq ((float) e.x));
    repaint();
}

} // namespace pastel
