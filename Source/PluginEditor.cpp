#include "PluginEditor.h"

namespace pastel
{

static constexpr int railWidth      = 178;
static constexpr int brandHeight    = 54;
static constexpr int transportHeight= 50;
static constexpr int inspectorHeight= 152;

PastelEditor::PastelEditor (PastelProcessor& p)
    : AudioProcessorEditor (&p), processor (p),
      canvas (p), rail (p), inspector (p), transport (p)
{
    setLookAndFeel (&lookAndFeel);

    rail.onEffectChosen      = [this] { inspector.refresh(); canvas.repaint(); };
    canvas.onSelectionChanged= [this] { inspector.refresh(); rail.repaint(); };
    transport.onCleared      = [this] { inspector.refresh(); canvas.repaint(); };

    addAndMakeVisible (canvas);
    addAndMakeVisible (rail);
    addAndMakeVisible (inspector);
    addAndMakeVisible (transport);

    setResizable (true, true);
    setResizeLimits (900, 560, 2200, 1400);
    setSize (1180, 680);
}

PastelEditor::~PastelEditor()
{
    setLookAndFeel (nullptr);
}

void PastelEditor::paint (juce::Graphics& g)
{
    Ink::paintPaper (g, getLocalBounds(), Ink::paperEdge, 2026);

    // ---- brand bar ----
    auto bar = getLocalBounds().removeFromTop (brandHeight);
    g.setColour (Ink::ink);
    g.fillRect (bar.removeFromBottom (2));

    auto text = bar.reduced (18, 0);
    g.setColour (Ink::ink);
    g.setFont (Ink::titleFont (26.0f));
    const juce::String word = "Pastel";
    g.drawText (word, text, juce::Justification::centredLeft, false);

    const float wordW = (float) g.getCurrentFont().getStringWidth (word);
    g.setColour (Ink::accent);
    g.fillEllipse ((float) text.getX() + wordW + 3.0f, (float) text.getCentreY() + 7.0f, 6.0f, 6.0f);

    g.setColour (Ink::ink.withAlpha (0.52f));
    g.setFont (Ink::monoFont (10.5f));
    g.drawText ("VOCAL PAINT", text.withTrimmedLeft ((int) wordW + 26), juce::Justification::centredLeft, false);
}

void PastelEditor::resized()
{
    auto area = getLocalBounds();
    area.removeFromTop (brandHeight);

    inspector.setBounds (area.removeFromBottom (inspectorHeight));
    rail.setBounds (area.removeFromLeft (railWidth));
    transport.setBounds (area.removeFromBottom (transportHeight));
    canvas.setBounds (area.reduced (10, 8));
}

} // namespace pastel
