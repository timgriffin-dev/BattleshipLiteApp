using BattleshipLiteData;
using BattleshipLiteData.Models;
using BattleshipLiteLogic;

namespace BattleshipLiteLogic.Tests;

public class GameLogicTests
{
    private static Player NewPlayer(string name = "Test")
    {
        var player = new Player { PlayerName = name };
        GameLogic.InitializeShotGrid(player);
        return player;
    }

    private static void Shoot(Player shooter, Player target, string square)
    {
        var (row, col) = GameLogic.SplitInputIntoRowAndColumn(square);
        var shot = new ShotResult { Row = row, Column = col, IsValidShot = true };
        bool isAHit = GameLogic.IdentifyShotResult(target, shot);
        GameLogic.RecordShotResult(shooter, target, shot, isAHit);
    }

    [Theory]
    [InlineData("A1")]
    [InlineData("e5")]
    public void PlaceShip_OnOpenSquare_Succeeds(string square)
    {
        var player = NewPlayer();

        Assert.True(GameLogic.PlaceShip(player, square));
        Assert.Single(player.ShipLocations);
        Assert.Equal(GridLocationStatus.Ship, player.ShipLocations[0].Status);
    }

    [Theory]
    [InlineData("F1")]
    [InlineData("A6")]
    [InlineData("A0")]
    public void PlaceShip_OffTheGrid_Fails(string square)
    {
        var player = NewPlayer();

        Assert.False(GameLogic.PlaceShip(player, square));
        Assert.Empty(player.ShipLocations);
    }

    [Fact]
    public void PlaceShip_OnTakenSquare_Fails()
    {
        var player = NewPlayer();
        GameLogic.PlaceShip(player, "B2");

        Assert.False(GameLogic.PlaceShip(player, "b2"));
        Assert.Single(player.ShipLocations);
    }

    [Theory]
    [InlineData("A")]
    [InlineData("A10")]
    [InlineData("AA")]
    public void PlaceShip_MalformedInput_Throws(string input)
    {
        // Today's behaviour: ConsoleUI catches this. See the spec's open question.
        Assert.ThrowsAny<Exception>(() => GameLogic.PlaceShip(NewPlayer(), input));
    }

    [Fact]
    public void Hit_SinksShipAndMarksShot()
    {
        var shooter = NewPlayer("Alice");
        var target = NewPlayer("Bob");
        GameLogic.PlaceShip(target, "C3");

        Shoot(shooter, target, "C3");

        Assert.Equal(GridLocationStatus.Sunk, target.ShipLocations.Single().Status);
        Assert.Equal(GridLocationStatus.Hit,
            shooter.ShotGrid.Single(s => s.Row == "C" && s.Column == 3).Status);
    }

    [Fact]
    public void Miss_MarksShotAndLeavesShips()
    {
        var shooter = NewPlayer("Alice");
        var target = NewPlayer("Bob");
        GameLogic.PlaceShip(target, "C3");

        Shoot(shooter, target, "D4");

        Assert.Equal(GridLocationStatus.Ship, target.ShipLocations.Single().Status);
        Assert.Equal(GridLocationStatus.Miss,
            shooter.ShotGrid.Single(s => s.Row == "D" && s.Column == 4).Status);
    }

    [Fact]
    public void Player_IsActiveAfterFourSinks_AndOutAfterFive()
    {
        var shooter = NewPlayer("Alice");
        var target = NewPlayer("Bob");
        string[] ships = { "A1", "B2", "C3", "D4", "E5" };
        foreach (var ship in ships) GameLogic.PlaceShip(target, ship);

        foreach (var ship in ships.Take(4)) Shoot(shooter, target, ship);
        Assert.True(GameLogic.PlayerStillActive(target));

        Shoot(shooter, target, ships[4]);
        Assert.False(GameLogic.PlayerStillActive(target));
    }

    [Fact]
    public void ShotCount_CountsHitsAndMisses_NotEmptySquares()
    {
        var shooter = NewPlayer("Alice");
        var target = NewPlayer("Bob");
        GameLogic.PlaceShip(target, "A1");
        Assert.Equal(0, GameLogic.GetShotCount(shooter));

        Shoot(shooter, target, "A1"); // hit
        Shoot(shooter, target, "A2"); // miss
        Shoot(shooter, target, "A3"); // miss

        Assert.Equal(3, GameLogic.GetShotCount(shooter));
    }
}
