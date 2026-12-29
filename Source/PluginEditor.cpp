#include "PluginEditor.h"

namespace pastel
{

static constexpr int headerH    = 36;
static constexpr int railW      = 162;
static constexpr int transportH = 38;
static constexpr int inspectorH = 92;
static constexpr int gap        = 8;

PastelEditor::PastelEditor (PastelProcessor& p)
    : juce::AudioProcessorEditor (&p), processor (p),
      canvas (p), rail (p), inspector (p), transport (p)
{
    setLookAndFeel (&lookAndFeel);

    canvas.onSelectionChanged    = [this] { refreshPanels(); };
    rail.onSelectionChanged      = [this] { refreshPanels(); };
    transport.onRegionsCleared   = [this] { refreshPanels(); };

    addAndMakeVisible (canvas);
    addAndMakeVisible (rail);
    addAndMakeVisible (inspector);
    addAndMakeVisible (transport);

    setResizable (true, true);
    setResizeLimits (1000, 600, 1900, 1100);
    setSize (1180, 700);
}

PastelEditor::~PastelEditor() { setLookAndFeel (nullptr); }

void PastelEditor::refreshPanels()
{
    inspector.refresh();
    rail.repaint();
    canvas.repaint();
}

void PastelEditor::resized()
{
    auto r = getLocalBounds();
    r.removeFromTop (headerH);
    r = r.reduced (gap, 0).withTrimmedBottom (gap);

    rail.setBounds (r.removeFromLeft (railW));
    r.removeFromLeft (gap);

    inspector.setBounds (r.removeFromBottom (inspectorH));
    r.removeFromBottom (6);
    transport.setBounds (r.removeFromBottom (transportH));
    r.removeFromBottom (6);
    canvas.setBounds (r);
}

void PastelEditor::paint (juce::Graphics& g)
{
    g.fillAll (Theme::background);

    auto header = getLocalBounds().withHeight (headerH).toFloat();
    g.setGradientFill ({ Theme::headerTop, 0.0f, header.getY(),
                         Theme::headerBot, 0.0f, header.getBottom(), false });
    g.fillRect (header);
    g.setColour (juce::Colour (0xff121214));
    g.fillRect (header.getX(), header.getBottom() - 1.0f, header.getWidth(), 1.0f);

    g.setColour (Theme::textHi);
    g.setFont (Theme::text (13.0f, true));
    g.drawText ("Pastel", 14, 0, 70, headerH, juce::Justification::centredLeft, false);

    g.setColour (Theme::textLo);
    g.setFont (Theme::text (10.5f));
    g.drawText ("Vocal Paint", 62, 0, 120, headerH, juce::Justification::centredLeft, false);

    // the transport panel reads from the host, so the header says so
    g.setFont (Theme::text (10.0f));
    g.setColour (Theme::textLo);
    g.drawText ("follows host transport", getLocalBounds().withHeight (headerH).withTrimmedRight (14),
                juce::Justification::centredRight, false);

    // the panel behind the transport strip
    Theme::fillPanel (g, transport.getBounds().toFloat(), Theme::panel, 6.0f);
}

} // namespace pastel
