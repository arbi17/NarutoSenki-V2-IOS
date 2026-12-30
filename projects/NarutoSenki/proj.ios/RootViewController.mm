#import "RootViewController.h"
#import "EAGLView.h"

@implementation RootViewController

- (UIInterfaceOrientationMask)supportedInterfaceOrientations
{
    return UIInterfaceOrientationMaskLandscape;
}

- (BOOL)shouldAutorotate
{
    return YES;
}

- (BOOL)prefersStatusBarHidden
{
    return YES;
}

- (BOOL)prefersHomeIndicatorAutoHidden
{
    return NO;
}

// The joystick and skill buttons sit at the screen edges, so the first swipe
// must reach the game instead of triggering a system gesture.
- (UIRectEdge)preferredScreenEdgesDeferringSystemGestures
{
    return UIRectEdgeAll;
}

@end

void getSafeAreaInPoints(float &left, float &right, float &bottom, float &screenHeight)
{
    left = right = bottom = screenHeight = 0;
    UIView *view = [EAGLView sharedEGLView];
    if (!view)
        return;
    screenHeight = MIN(view.bounds.size.width, view.bounds.size.height);
    if (@available(iOS 11.0, *))
    {
        UIEdgeInsets insets = view.safeAreaInsets;
        left = insets.left;
        right = insets.right;
        bottom = insets.bottom;
    }
}
