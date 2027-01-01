using System.Diagnostics;

namespace Core;

// one clock keeps map, leaderboard and lap counter in sync
// telemetry and race control messages can use same time later
// maybe separate clock for what-if races from point they split
public sealed class ReplayClock(double start
                                , double end)
{
    // internal time tracking csharp integrated 
    private readonly Stopwatch watch = new();

    public double Seconds => Math.Min(start + watch.Elapsed.TotalSeconds
                                      , end);

    public bool Finished => Seconds >= end;

    // next, hook these up to playback buttons
    public void Play() => watch.Start();
    public void Pause() => watch.Stop();

    // maybe add playback speed, rewind and jump to lap
    // could also sync replay with the actual race footage only on live version low priority
}
