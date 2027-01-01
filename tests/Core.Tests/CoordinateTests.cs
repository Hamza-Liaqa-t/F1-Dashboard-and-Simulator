using System.Xml.Linq;
using Microsoft.AspNetCore.Components.Web;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;
using ReplayApp.Pages;

namespace Core.Tests;

public class CoordinateTests
{
    // checking both coordinates since swapping x and y doesn't change the distance
    // use different values for x and y so a swap shows up
    [Theory]
    [InlineData(80, 30, 80, -30)]
    [InlineData(10, 20, 10, -20)]
    [InlineData(10, 60, 10, -60)]
    [InlineData(-25, 40, -25, -40)]
    [InlineData(50, -15, 50, 15)]
    [InlineData(0, 20, 0, -20)]
    public void ToSvg_KeepsXAndReversesY(double x
                                         , double y
                                         , double expectedX
                                         , double expectedY)
    {
        var dot = new Dot(x
                          , y
                          , 0);

        var actual = Track.ToSvg(dot);

        Assert.Equal(expectedX
                     , actual.X);
        Assert.Equal(expectedY
                     , actual.Y);
    }

    [Fact]
    public async Task Home_FirstFrame_DrawsCarAtFirstTrackPoint()
    {
        await using var services = new ServiceCollection().AddLogging().BuildServiceProvider();
        await using var renderer = new HtmlRenderer(services
                                                    , services.GetRequiredService<ILoggerFactory>());

        var html = await renderer.Dispatcher.InvokeAsync(async () =>
        {
            var page = await renderer.RenderComponentAsync<Home>();
            return page.ToHtmlString();
        });

        var start = html.IndexOf("<svg"
                                 , StringComparison.Ordinal);
        var end = html.IndexOf("</svg>"
                               , StringComparison.Ordinal);
        Assert.True(start >= 0 && end > start
                    , "Expected the example track to be visible.");

        var svg = XElement.Parse(html[start..(end + "</svg>".Length)]);
        var track = Assert.Single(svg.Elements("polygon"));
        var car = Assert.Single(svg.Elements("circle"));

        // first recording is (10, 20), SVG is (10, -20)
        // compare car and track with expected point because both could be off the same way
        Assert.Equal("10,-20"
                     , track.Attribute("points")?.Value.Split(' ')[0]);
        Assert.Equal("10"
                     , car.Attribute("cx")?.Value);
        Assert.Equal("-20"
                     , car.Attribute("cy")?.Value);
    }
}