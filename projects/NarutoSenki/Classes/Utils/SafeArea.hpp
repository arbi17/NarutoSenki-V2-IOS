#pragma once
#include "cocos2d.h"
#include <algorithm>

// Joystick and touch buttons instead of the keyboard layout. A desktop build can define it to check the phone layout.
#ifndef TOUCH_HUD
#define TOUCH_HUD (CC_TARGET_PLATFORM == CC_PLATFORM_ANDROID || CC_TARGET_PLATFORM == CC_PLATFORM_IOS)
#endif

#if CC_TARGET_PLATFORM == CC_PLATFORM_IOS
// Implemented in proj.ios/RootViewController.mm, in points
void getSafeAreaInPoints(float &left, float &right, float &bottom, float &screenHeight);
#endif

// Space to keep free of controls, in game units.
// Both sides use the larger inset, so turning the phone around never puts the camera over a button.
struct SafeArea
{
	float side = 0;
	float bottom = 0;

	// Used on platforms without a camera cutout, for layout checks
	static SafeArea &simulated()
	{
		static SafeArea area;
		return area;
	}

	static SafeArea get()
	{
#if CC_TARGET_PLATFORM == CC_PLATFORM_IOS
		float left = 0, right = 0, bottom = 0, height = 0;
		getSafeAreaInPoints(left, right, bottom, height);
		if (height <= 0)
			return {};
		float scale = cocos2d::CCDirector::sharedDirector()->getWinSize().height / height;
		return {std::max(left, right) * scale, bottom * scale};
#else
		return simulated();
#endif
	}
};
