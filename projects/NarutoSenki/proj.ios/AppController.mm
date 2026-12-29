#import "AppController.h"
#import "EAGLView.h"
#import "cocos2d.h"
#import "AppDelegate.h"
#import "RootViewController.h"
#include <stdio.h>
#include <unistd.h>

@implementation AppController

static AppDelegate s_sharedApplication;

// Sideloaded builds have no attached console, so keep the log in Documents/console.log.
static void redirectLog()
{
    if (isatty(STDERR_FILENO))
        return;
    NSString *dir = [NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES) firstObject];
    const char *path = [[dir stringByAppendingPathComponent:@"console.log"] fileSystemRepresentation];
    freopen(path, "w", stdout);
    freopen(path, "a", stderr);
    setvbuf(stdout, NULL, _IOLBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);
}

- (BOOL)application:(UIApplication *)application didFinishLaunchingWithOptions:(NSDictionary *)launchOptions
{
    redirectLog();

    CGRect bounds = [[UIScreen mainScreen] bounds];
    window = [[UIWindow alloc] initWithFrame:bounds];

    // The game is landscape only, but iOS may still report portrait bounds at launch.
    CGRect frame = CGRectMake(0, 0, MAX(bounds.size.width, bounds.size.height), MIN(bounds.size.width, bounds.size.height));
    EAGLView *glView = [EAGLView viewWithFrame:frame
                                   pixelFormat:kEAGLColorFormatRGBA8
                                   depthFormat:GL_DEPTH24_STENCIL8_OES
                            preserveBackbuffer:NO
                                    sharegroup:nil
                                 multiSampling:NO
                               numberOfSamples:0];
    // Joystick and attack buttons are used at the same time.
    [glView setMultipleTouchEnabled:YES];

    viewController = [[RootViewController alloc] initWithNibName:nil bundle:nil];
    viewController.view = glView;
    [window setRootViewController:viewController];
    [window makeKeyAndVisible];

    [application setIdleTimerDisabled:YES];

    cocos2d::CCApplication::sharedApplication()->run();
    return YES;
}

- (void)applicationWillResignActive:(UIApplication *)application
{
    cocos2d::CCDirector::sharedDirector()->pause();
}

- (void)applicationDidBecomeActive:(UIApplication *)application
{
    cocos2d::CCDirector::sharedDirector()->resume();
}

- (void)applicationDidEnterBackground:(UIApplication *)application
{
    cocos2d::CCApplication::sharedApplication()->applicationDidEnterBackground();
}

- (void)applicationWillEnterForeground:(UIApplication *)application
{
    cocos2d::CCApplication::sharedApplication()->applicationWillEnterForeground();
}

- (void)applicationDidReceiveMemoryWarning:(UIApplication *)application
{
    cocos2d::CCDirector::sharedDirector()->purgeCachedData();
}

- (void)dealloc
{
    [viewController release];
    [window release];
    [super dealloc];
}

@end
