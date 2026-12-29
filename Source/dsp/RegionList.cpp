#include "RegionList.h"
#include "effects/EffectFactory.h"

namespace pastel
{

static const juce::Identifier idRegions  { "regions" };
static const juce::Identifier idRegion   { "region" };
static const juce::Identifier pId        { "id" };
static const juce::Identifier pEffect    { "effect" };
static const juce::Identifier pStart     { "start" };
static const juce::Identifier pEnd       { "end" };

void RegionList::publish()
{
    const int next = 1 - liveIndex.load();
    snapshots[(size_t) next] = editable;          // message thread allocates, not audio
    liveIndex.store (next);
    if (listener) listener();
}

int RegionList::add (int effectId, double startPpq, double endPpq)
{
    if (endPpq < startPpq) std::swap (startPpq, endPpq);

    Region r;
    r.id       = nextId++;
    r.effectId = effectId;
    r.startPpq = startPpq;
    r.endPpq   = endPpq;
    // a new region starts on the effect's own defaults, not on a bare 0.5
    r.params   = EffectFactory::getInfo (effectId).defaults;
    editable.push_back (r);
    publish();
    return r.id;
}

void RegionList::remove (int id)
{
    auto it = std::remove_if (editable.begin(), editable.end(),
                              [id] (const Region& r) { return r.id == id; });
    if (it != editable.end())
    {
        editable.erase (it, editable.end());
        publish();
    }
}

void RegionList::clear()
{
    if (editable.empty()) return;
    editable.clear();
    publish();
}

void RegionList::setBounds (int id, double startPpq, double endPpq)
{
    if (endPpq < startPpq) std::swap (startPpq, endPpq);
    for (auto& r : editable)
        if (r.id == id) { r.startPpq = startPpq; r.endPpq = endPpq; publish(); return; }
}

void RegionList::setParam (int id, int paramIndex, float value)
{
    if (! juce::isPositiveAndBelow (paramIndex, numRegionParams)) return;
    for (auto& r : editable)
        if (r.id == id) { r.params[(size_t) paramIndex] = juce::jlimit (0.0f, 1.0f, value); publish(); return; }
}

void RegionList::setEffect (int id, int effectId)
{
    for (auto& r : editable)
        if (r.id == id)
        {
            // the six slots mean something different for every effect, so
            // the new effect's defaults come with it
            r.effectId = effectId;
            r.params   = EffectFactory::getInfo (effectId).defaults;
            publish();
            return;
        }
}

const Region* RegionList::find (int id) const noexcept
{
    for (const auto& r : editable)
        if (r.id == id) return &r;
    return nullptr;
}

const Region* RegionList::hitTest (double ppq) const noexcept
{
    const Region* found = nullptr;
    for (const auto& r : editable)
        if (r.contains (ppq)) found = &r;      // later regions sit on top
    return found;
}

juce::ValueTree RegionList::toValueTree() const
{
    juce::ValueTree tree { idRegions };
    for (const auto& r : editable)
    {
        juce::ValueTree n { idRegion };
        n.setProperty (pId,     r.id,       nullptr);
        n.setProperty (pEffect, r.effectId, nullptr);
        n.setProperty (pStart,  r.startPpq, nullptr);
        n.setProperty (pEnd,    r.endPpq,   nullptr);
        for (int i = 0; i < numRegionParams; ++i)
            n.setProperty ("p" + juce::String (i), r.params[(size_t) i], nullptr);
        tree.appendChild (n, nullptr);
    }
    return tree;
}

void RegionList::fromValueTree (const juce::ValueTree& tree)
{
    editable.clear();
    nextId = 1;

    if (tree.hasType (idRegions))
    {
        for (const auto& n : tree)
        {
            if (! n.hasType (idRegion)) continue;
            Region r;
            r.id       = (int)    n.getProperty (pId,     nextId);
            r.effectId = (int)    n.getProperty (pEffect, 0);
            r.startPpq = (double) n.getProperty (pStart,  0.0);
            r.endPpq   = (double) n.getProperty (pEnd,    0.0);
            for (int i = 0; i < numRegionParams; ++i)
                r.params[(size_t) i] = (float) n.getProperty ("p" + juce::String (i), 0.5);
            nextId = juce::jmax (nextId, r.id + 1);
            editable.push_back (r);
        }
    }
    publish();
}

} // namespace pastel
