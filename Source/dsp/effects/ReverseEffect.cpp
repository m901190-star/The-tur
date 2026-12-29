#include "ReverseEffect.h"

namespace pastel
{

void ReverseEffect::prepare (double sampleRate, int, int) { sr = sampleRate; }
void ReverseEffect::reset() {}

void ReverseEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    if (ctx.capture == nullptr) return;

    const float  speed   = 0.5f + ctx.p (0) * 1.5f;        // Speed
    const float  chunkN  = ctx.p (1);                      // Chunk: whole region, or in pieces
    const float  fade    = 0.002f + ctx.p (2) * 0.048f;    // Edge fade, s
    const float  mix     = ctx.p (5);
    const int    chans   = buffer.getNumChannels();

    const double regionLen = ctx.regionEndPpq - ctx.regionStartPpq;
    if (regionLen <= 0.0) return;

    // 1 piece at the bottom of the knob, up to 8 at the top
    const int    pieces  = juce::jlimit (1, 8, (int) (1.0f + chunkN * 7.0f + 0.5f));
    const double pieceLen = regionLen / pieces;
    const double fadePpq  = ctx.capture->samplesToPpq (fade * sr);

    for (int n = 0; n < num; ++n)
    {
        const double sincePpq = ctx.ppqAt (n) - ctx.regionStartPpq;
        const double pieceIdx = std::floor (sincePpq / pieceLen);
        const double inPiece  = sincePpq - pieceIdx * pieceLen;

        // read the piece from its end back to its start
        const double readPpq = ctx.regionStartPpq + pieceIdx * pieceLen
                             + (pieceLen - inPiece * speed);

        float g = 1.0f;
        if (fadePpq > 0.0)
        {
            g = (float) juce::jmin (1.0, inPiece / fadePpq);
            g *= (float) juce::jmin (1.0, (pieceLen - inPiece) / fadePpq);
        }

        for (int c = 0; c < chans; ++c)
        {
            float* d = buffer.getWritePointer (c);
            const float dry = d[start + n];
            const float wet = ctx.capture->read (c, readPpq) * g;
            d[start + n] = dry + mix * (wet - dry);
        }
    }
}

} // namespace pastel
