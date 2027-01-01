using Core;

namespace ReplayApp;

public static class ExampleRace
{
    public static Race Create()
    {
        // hardcoded for now, no race file needed
        double[] seconds = [0, 1, 2, 3, 4, 5];
        double[] x = [10, 40, 80, 90, 50, 10];
        double[] y = [20, 10, 30, 70, 90, 60];

        var dots = Car.BuildDots(seconds
                                 , x
                                 , y);

        var lap = new Lap(1
                          , 0
                          , 6);

        var car = new Car(4
                          , dots
                          , [lap]);

        return new Race(1
                        , [car]);
    }
}
