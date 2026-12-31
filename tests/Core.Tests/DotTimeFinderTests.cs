namespace Core.Tests;

public class DotTimeFinderTests
{
    [Fact]
    public void Find_TimeBetweenTwoDots_ReturnsDotBeforeAndAfter()
    {
        //public record class Dot(double X, double Y, double Seconds)
            
        // Arrange
        var dotAt10 = new Dot(X: 10, Y: 11, Seconds: 10);
        var dotAt11 = new Dot(X: 12, Y: 13, Seconds: 11);
        var dotAt12 = new Dot(X: 14, Y: 15, Seconds: 12);

        var dots = new[] { dotAt10, dotAt11, dotAt12 };

        // Act
        var actual = DotTimeFinder.Find(dots, 11.4);

        // Assert
        var result = Assert.IsType<DotsBeforeAfter>(actual.Value);

        // checks before is 10 second dot and 12 is after dot
        Assert.Equal(dotAt11, result.Before);
        Assert.Equal(dotAt12, result.After);
    }

    [Fact]
    public void Find_ExactTime_ReturnsDotExact()
    {
        // Arrange
        var dotAt10 = new Dot(X: 10, Y: 11, Seconds: 10);
        var dotAt11 = new Dot(X: 12, Y: 13, Seconds: 11);
        var dotAt12 = new Dot(X: 14, Y: 15, Seconds: 12);

        var dots = new[] { dotAt10, dotAt11, dotAt12 };

        
        
        // Act
        var actual = DotTimeFinder.Find(dots, 11);

        
        
        // Assert
        var result = Assert.IsType<Dot>(actual.Value);

        Assert.Equal(dotAt11, result);
    }
    
    // need test for when starts at 0,0
    // need faster search (binary search)#
    
    // 
    
}



