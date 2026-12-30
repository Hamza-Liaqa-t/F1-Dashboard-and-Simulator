namespace Core.Tests;

public class SessionLabelTests
{
    [Fact]
    public void Test_SessionLabel()
    {
        // holds a number that just says what race this is 
        SessionLabel first = new(10001);
        SessionLabel second = new(10001);
        
        //checks if equal
        Assert.Equal(first, second);
    }
    
    [Fact]
    public void Test2()
    {
        // 1. a second label with a diff number
        SessionLabel first = new(10001);
        SessionLabel second = new(10002);
        
        // 2. checks if not equal
        Assert.NotEqual(first, second);
    }
    
}
