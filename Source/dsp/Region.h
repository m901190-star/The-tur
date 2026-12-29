#pragma once
#include <array>

namespace pastel
{

/** The six per-region knobs. Every effect reads the same six slots and
    gives them its own meaning; the UI gets the names from EffectInfo. */
inline constexpr int numRegionParams = 6;

using RegionParams = std::array<float, numRegionParams>;   // all normalised 0..1

/** A painted stretch of the timeline. Positions are in quarter notes from
    the start of the capture window, so a region stays locked to the host
    grid when the tempo changes. */
struct Region
{
    int   id        = 0;
    int   effectId  = 0;
    double startPpq = 0.0;
    double endPpq   = 0.0;
    RegionParams params { 0.5f, 0.5f, 0.5f, 0.5f, 0.5f, 1.0f };

    double lengthPpq() const noexcept { return endPpq - startPpq; }
    bool contains (double ppq) const noexcept { return ppq >= startPpq && ppq < endPpq; }
    bool overlaps (double a, double b) const noexcept { return startPpq < b && endPpq > a; }
};

} // namespace pastel
