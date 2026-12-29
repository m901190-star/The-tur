#include "PaintCanvas.h"
#include "../dsp/effects/EffectFactory.h"

namespace pastel
{

static constexpr int   envelopePoints = 1400;
static constexpr float rulerHeight    = 17.0f;
static constexpr float grabWidth      = 7.0f;

PaintCanvas::PaintCanvas (PastelProcessor& p) : processor (p)
{
    peaks.resize (envelopePoints);
    startTimerHz (30);
}

juce::Rectangle<float> PaintCanvas::canvasArea() const
{
    return getLocalBounds().toFloat().reduced (1.0f).withTrimmedTop (rulerHeight);
}

float PaintCanvas::ppqToX (double ppq) const
{
    const auto a = canvasArea();
    const double w = juce::jmax (1.0, processor.getWindowPpq());
    return a.getX() + (float) (ppq / w) * a.getWidth();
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
    constexpr double grid = 0.25;                      // sixteenths
    return std::round (ppq / grid) * grid;
}

void PaintCanvas::resized() { refreshEnvelope(); }

void PaintCanvas::refreshEnvelope()
{
    const double window = processor.getWindowPpq();
    std::vector<float> lo ((size_t) envelopePoints), hi ((size_t) envelopePoints);
    processor.getCapture().getEnvelope (0.0, window, lo.data(), hi.data(), envelopePoints);

    for (int i = 0; i < envelopePoints; ++i)
        peaks[(size_t) i] = { hi[(size_t) i], lo[(size_t) i] };

    lastWindowPpq = window;
}

void PaintCanvas::timerCallback()
{
    if (processor.isCapturing() || ++envelopeCountdown > 6 || lastWindowPpq != processor.getWindowPpq())
    {
        envelopeCountdown = 0;
        refreshEnvelope();
    }
    repaint();
}

void PaintCanvas::paintRuler (juce::Graphics& g, juce::Rectangle<float> r)
{
    g.setColour (juce::Colour (0xff1A1A1D));
    g.fillRect (r);
    g.setColour (Theme::line);
    g.fillRect (r.getX(), r.getBottom() - 1.0f, r.getWidth(), 1.0f);

    const double window = juce::jmax (1.0, processor.getWindowPpq());
    const int    bars   = (int) std::ceil (window / beatsPerBar);
    const float  barW   = canvasArea().getWidth() / (float) juce::jmax (1, bars);
    const int    step   = barW < 34.0f ? 4 : (barW < 64.0f ? 2 : 1);

    g.setFont (Theme::text (9.0f));
    for (int bar = 0; bar < bars; bar += step)
    {
        const float x = ppqToX (bar * beatsPerBar);
        g.setColour (Theme::line);
        g.fillRect (x, r.getY() + 5.0f, 1.0f, r.getHeight() - 6.0f);
        g.setColour (Theme::textLo);
        g.drawText (juce::String (bar + 1), juce::Rectangle<float> (x + 4.0f, r.getY(), 30.0f, r.getHeight()),
                    juce::Justification::centredLeft, false);
    }
}

void PaintCanvas::paint (juce::Graphics& g)
{
    auto full = getLocalBounds().toFloat();
    Theme::fillPanel (g, full, Theme::display, 6.0f);

    {
        juce::Graphics::ScopedSaveState clipToPanel (g);
        juce::Path rounded;
        rounded.addRoundedRectangle (full, 6.0f);
        g.reduceClipRegion (rounded);
        paintRuler (g, full.withHeight (rulerHeight));
    }

    const auto area = canvasArea();
    const float midY = area.getCentreY();
    const float amp  = area.getHeight() * 0.40f;

    // bar lines, behind everything
    const double window = juce::jmax (1.0, processor.getWindowPpq());
    const int bars = (int) std::ceil (window / beatsPerBar);
    g.setColour (juce::Colour (0x14FFFFFF));
    for (int bar = 1; bar < bars; ++bar)
        g.fillRect (ppqToX (bar * beatsPerBar), area.getY(), 1.0f, area.getHeight());
    g.setColour (juce::Colour (0x18FFFFFF));
    g.fillRect (area.getX(), midY, area.getWidth(), 1.0f);

    const auto& regions = processor.getRegions().getAll();

    if (! processor.getCapture().hasContent() && regions.empty())
    {
        g.setColour (Theme::textLo);
        g.setFont (Theme::text (12.0f));
        g.drawText ("Arm Capture and play the host to record a take",
                    area, juce::Justification::centred, false);
        return;
    }

    // the take in grey, wherever no region covers it
    std::vector<juce::Range<float>> covered;
    covered.reserve (regions.size());
    for (const auto& r : regions)
        covered.push_back ({ ppqToX (r.startPpq), ppqToX (r.endPpq) });

    RegionRenderer::paintBareWave (g, area, peaks, midY, amp, covered);

    const int selected = processor.getSelectedRegion();
    for (const auto& r : regions)
        RegionRenderer::paint (g, r.effectId, area, ppqToX (r.startPpq), ppqToX (r.endPpq),
                               peaks, midY, amp, r.id == selected);
    for (const auto& r : regions)
        RegionRenderer::paintTag (g, r.effectId, area, ppqToX (r.startPpq), ppqToX (r.endPpq));

    // the stretch being painted right now
    if (drag == painting)
    {
        const float x0 = ppqToX (juce::jmin (paintStart, paintEnd));
        const float x1 = ppqToX (juce::jmax (paintStart, paintEnd));
        const auto  c  = EffectFactory::getColour (processor.getSelectedEffect());

        g.setColour (c.withAlpha (0.18f));
        g.fillRect (x0, area.getY(), x1 - x0, area.getHeight());
        g.setColour (c);
        g.fillRect (x0, area.getY(), 1.0f, area.getHeight());
        g.fillRect (x1 - 1.0f, area.getY(), 1.0f, area.getHeight());
    }
    else if (hoverPpq >= 0.0)
    {
        g.setColour (juce::Colour (0x30FFFFFF));
        g.fillRect (ppqToX (snap (hoverPpq)), area.getY(), 1.0f, area.getHeight());
    }

    if (processor.isPlaying())
    {
        const float x = ppqToX (std::fmod (processor.getPlayheadPpq(), window));
        g.setColour (Theme::playhead);
        g.fillRect (x, full.getY() + 2.0f, 1.5f, full.getHeight() - 4.0f);
    }

    Theme::outline (g, full, juce::Colour (0xff2E2E34), 6.0f);
}

void PaintCanvas::mouseDown (const juce::MouseEvent& e)
{
    const double ppq = xToPpq ((float) e.position.x);
    auto& list = processor.getRegions();

    if (e.mods.isRightButtonDown() || e.mods.isAltDown())
    {
        if (const auto* hit = list.hitTest (ppq))
        {
            list.remove (hit->id);
            processor.setSelectedRegion (-1);
            if (onSelectionChanged) onSelectionChanged();
        }
        return;
    }

    // a selected region's ends are grab handles
    if (const auto* sel = list.find (processor.getSelectedRegion()))
    {
        const float x = (float) e.position.x;
        if (std::abs (x - ppqToX (sel->startPpq)) < grabWidth) { drag = resizingStart; dragRegion = sel->id; return; }
        if (std::abs (x - ppqToX (sel->endPpq))   < grabWidth) { drag = resizingEnd;   dragRegion = sel->id; return; }
    }

    if (const auto* hit = list.hitTest (ppq))
    {
        processor.setSelectedRegion (hit->id);
        if (onSelectionChanged) onSelectionChanged();
        return;
    }

    drag = painting;
    paintStart = paintEnd = snap (ppq);
}

void PaintCanvas::mouseDrag (const juce::MouseEvent& e)
{
    const double ppq = snap (xToPpq ((float) e.position.x));
    auto& list = processor.getRegions();

    if (drag == painting) { paintEnd = ppq; repaint(); return; }

    if (drag == resizingStart || drag == resizingEnd)
    {
        if (const auto* r = list.find (dragRegion))
        {
            constexpr double minLen = 0.25;
            if (drag == resizingStart)
                list.setBounds (r->id, juce::jmin (ppq, r->endPpq - minLen), r->endPpq);
            else
                list.setBounds (r->id, r->startPpq, juce::jmax (ppq, r->startPpq + minLen));
            repaint();
        }
    }
}

void PaintCanvas::mouseUp (const juce::MouseEvent&)
{
    if (drag == painting)
    {
        const double a = juce::jmin (paintStart, paintEnd);
        const double b = juce::jmax (paintStart, paintEnd);

        if (b - a >= 0.25)
        {
            const int id = processor.getRegions().add (processor.getSelectedEffect(), a, b);
            processor.setSelectedRegion (id);
            if (onSelectionChanged) onSelectionChanged();
        }
    }

    drag = none;
    dragRegion = -1;
    repaint();
}

void PaintCanvas::mouseMove (const juce::MouseEvent& e)
{
    hoverPpq = xToPpq ((float) e.position.x);

    auto cursor = juce::MouseCursor::NormalCursor;
    if (const auto* sel = processor.getRegions().find (processor.getSelectedRegion()))
    {
        const float x = (float) e.position.x;
        if (std::abs (x - ppqToX (sel->startPpq)) < grabWidth
         || std::abs (x - ppqToX (sel->endPpq))   < grabWidth)
            cursor = juce::MouseCursor::LeftRightResizeCursor;
    }
    setMouseCursor (cursor);
    repaint();
}

void PaintCanvas::mouseExit (const juce::MouseEvent&) { hoverPpq = -1.0; repaint(); }

} // namespace pastel
