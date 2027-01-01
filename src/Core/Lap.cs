namespace Core;

// some laps have no duration, 0 would mean something else
public record Lap(int Number
                  , double Start
                  , double? Duration);
