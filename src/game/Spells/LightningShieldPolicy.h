#pragma once
#include <cstdint>

namespace LightningShield
{
// Damage spells only, excluding the shield auras and other Shaman spells.
constexpr bool IsDischarge(uint32_t id)
{
    switch (id)
    {
        case 26364: case 26365: case 26366: case 26367: case 26369:
        case 26370: case 26363: case 26371: case 26372: case 49278: case 49279:
            return true;
        default:
            return false;
    }
}
}
