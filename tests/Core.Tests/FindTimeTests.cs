namespace Core.Tests;

public class FindTimeTests
{
    [Fact]
public void Find_ReplayPastLastDot_ReturnsNoCurrentDots()
{
    // Arrange
    var dotAt10 = new Dot(X: 10, Y: 11, Seconds: 10);
    var dotAt11 = new Dot(X: 12, Y: 13, Seconds: 11);
    var dotAt12 = new Dot(X: 14, Y: 15, Seconds: 12);

    var dots = new[] { dotAt10, dotAt11, dotAt12 };

    // Act
    // The last dot is at 12 seconds, but replay is at 50.
    var actual = DotTimeFinder.Find(dots, 50);

    // Assert
    Assert.IsType<NoCurrentDots>(actual.Value);
}

[Fact]
public void Find_ReplayBeforeFirstDot_ReturnsNoCurrentDots()
{
    // Arrange
    var dotAt10 = new Dot(X: 10, Y: 11, Seconds: 10);
    var dotAt11 = new Dot(X: 12, Y: 13, Seconds: 11);

    var dots = new[] { dotAt10, dotAt11 };

    // Act
    // This car's first dot still a second away.
    var actual = DotTimeFinder.Find(dots, 9);

    // Assert
    Assert.IsType<NoCurrentDots>(actual.Value);
}

[Fact]
public void Find_CarHasNoDots_ReturnsNoCurrentDots()
{
    // Arrange
    var dots = Array.Empty<Dot>();

    // Act
    var actual = DotTimeFinder.Find(dots, 11);

    // Assert
    Assert.IsType<NoCurrentDots>(actual.Value);
}

[Fact]
public void Find_RaceStartsAtZero_ReturnsFirstDot()
{
    // Arrange
    // The car can start (0, 0) at zero seconds.
    var dotAt0 = new Dot(X: 0, Y: 0, Seconds: 0);
    var dotAt1 = new Dot(X: 12, Y: 13, Seconds: 1);

    var dots = new[] { dotAt0, dotAt1 };

    // Act
    var actual = DotTimeFinder.Find(dots, 0);

    // Assert
    var result = Assert.IsType<Dot>(actual.Value);

    Assert.Equal(dotAt0, result);
}

[Fact]
public void Find_ReplayJumpsBackwards_ReturnsDotsAroundNewTime()
{
    // Arrange
    var dotAt0 = new Dot(X: 0, Y: 0, Seconds: 0);
    var dotAt2 = new Dot(X: 12, Y: 13, Seconds: 2);
    var dotAt9 = new Dot(X: 14, Y: 15, Seconds: 9);

    var dots = new[] { dotAt0, dotAt2, dotAt9 };

    // Act
    // Jump back from 7 seconds to 1 without changing the order of the dots.
    var beforeJump = DotTimeFinder.Find(dots, 7);
    var afterJump = DotTimeFinder.Find(dots, 1);

    // Assert
    var at7 = Assert.IsType<DotsBeforeAfter>(beforeJump.Value);
    var at1 = Assert.IsType<DotsBeforeAfter>(afterJump.Value);

    Assert.Equal(dotAt2, at7.Before);
    Assert.Equal(dotAt9, at7.After);

    // The dot at 0 seconds still counts as the earlier dot.
    Assert.Equal(dotAt0, at1.Before);
    Assert.Equal(dotAt2, at1.After);
}
}