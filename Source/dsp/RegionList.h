#pragma once
#include "Region.h"
#include <juce_data_structures/juce_data_structures.h>
#include <vector>

namespace pastel
{

/** The painted regions.

    The audio thread only ever reads `snapshot`, which the message thread
    swaps in whole. No allocation and no locking happen in process().  */
class RegionList
{
public:
    using Listener = std::function<void()>;

    // ---- message thread ----
    int  add (int effectId, double startPpq, double endPpq);
    void remove (int id);
    void clear();
    void setBounds (int id, double startPpq, double endPpq);
    void setParam (int id, int paramIndex, float value);
    void setEffect (int id, int effectId);

    const std::vector<Region>& getAll() const noexcept { return editable; }
    const Region* find (int id) const noexcept;
    /** Topmost region at this position, or nullptr. */
    const Region* hitTest (double ppq) const noexcept;

    juce::ValueTree toValueTree() const;
    void fromValueTree (const juce::ValueTree&);

    void onChange (Listener l) { listener = std::move (l); }

    // ---- audio thread ----
    /** The list the audio thread must use. Never resized while in use. */
    const std::vector<Region>& getSnapshot() const noexcept
    {
        return snapshots[(size_t) liveIndex.load()];
    }

private:
    void publish();

    std::vector<Region> editable;
    std::vector<Region> snapshots[2];
    std::atomic<int>    liveIndex { 0 };
    int      nextId = 1;
    Listener listener;
};

} // namespace pastel
