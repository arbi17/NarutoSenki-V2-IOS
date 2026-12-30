#import "AppController.h"
#import "EAGLView.h"
#import "cocos2d.h"
#import "AppDelegate.h"
#import "RootViewController.h"
#include <execinfo.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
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
    // Keep the log of the previous run: after a crash, the game is often reopened before the log is read.
    const char *previous = [[dir stringByAppendingPathComponent:@"console-previous.log"] fileSystemRepresentation];
    rename(path, previous);
    freopen(path, "w", stdout);
    freopen(path, "a", stderr);
    setvbuf(stdout, NULL, _IOLBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);
}

// Test builds: write the call stack to console.log, then let iOS handle the crash as usual.
static void onCrash(int sig)
{
    static const char msg[] = "\n=== CRASH ===\nsignal: ";
    write(STDERR_FILENO, msg, sizeof(msg) - 1);
    const char num[3] = { (char)('0' + sig / 10), (char)('0' + sig % 10), '\n' };
    write(STDERR_FILENO, num, 3);
    void *frames[64];
    backtrace_symbols_fd(frames, backtrace(frames, 64), STDERR_FILENO);
    signal(sig, SIG_DFL);
    raise(sig);
}

static void installCrashLog()
{
    // backtrace() loads its helper library on first use, which is not safe inside a handler.
    void *warmup[2];
    backtrace(warmup, 2);
    const int sigs[] = { SIGSEGV, SIGBUS, SIGABRT, SIGILL, SIGTRAP, SIGFPE };
    for (size_t i = 0; i < sizeof(sigs) / sizeof(sigs[0]); ++i)
        signal(sigs[i], onCrash);
}

- (BOOL)application:(UIApplication *)application didFinishLaunchingWithOptions:(NSDictionary *)launchOptions
{
    redirectLog();
    installCrashLog();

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
