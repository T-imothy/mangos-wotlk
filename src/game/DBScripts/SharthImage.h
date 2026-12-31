#pragma once
#include <cstdint>

namespace SharthImage
{
// Aggro can interrupt any point of the waypoint cycle, including the
// interval before 1855401 summons the image or after 1855410 dismisses it.
constexpr bool IsOptionalStep(bool relay, uint32_t map, uint32_t id, uint32_t delay,
                              uint32_t buddy, uint32_t radius, uint32_t flags,
                              bool dismiss, bool face)
{
    if (!relay || map != 530 || delay || buddy != 21504) return false;
    return (id == 10025 && dismiss && radius == 10 && flags == 0) ||
           (id == 10027 && face && radius == 30 && flags == 3);
}

template<class T> T* Actor(T* source, T* target)
{
    if (source && source->GetEntry() == 18554) return source;
    if (target && target->GetEntry() == 18554) return target;
    return nullptr;
}
}
