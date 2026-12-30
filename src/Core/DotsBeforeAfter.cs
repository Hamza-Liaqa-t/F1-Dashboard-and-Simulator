namespace Core;

public record class DotsBeforeAfter
{
    // small object that holds a result. 
    // the result contains the closest Dots before and after requested timeframe
    // where a dot is missing need to try and get 3 values before, exact, and after, each is a dot object
    
    // errors shouldn't compound, new accurate dots many times a second
    
    // linear interpolation to get position of car between 2 dots csharp handles natively
    
    // add an angle check at some point, the path to draw the map can only be had such an angle 
    
    
    
}


