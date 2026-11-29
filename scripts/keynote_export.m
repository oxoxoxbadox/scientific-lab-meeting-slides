// Local Keynote import/export without opening or closing a user's existing presentation.
#import <Cocoa/Cocoa.h>
#import <ScriptingBridge/ScriptingBridge.h>

@protocol KeynoteApp
- (id)open:(NSURL *)file;
- (SBElementArray *)documents;
@end

@protocol KeynoteDocument
- (void)exportTo:(NSURL *)file as:(uint32_t)format withProperties:(NSDictionary *)options;
@end

int main(int argc, const char **argv) {
    @autoreleasepool {
        if (argc != 3) return 2;
        NSURL *source = [NSURL fileURLWithPath:@(argv[1])];
        NSURL *output = [NSURL fileURLWithPath:@(argv[2])];
        NSWorkspace *workspace = NSWorkspace.sharedWorkspace;
        NSString *bundleID = @"com.apple.iWork.Keynote";
        NSURL *appURL = [workspace URLForApplicationWithBundleIdentifier:bundleID];
        if (!appURL) { NSLog(@"Keynote is unavailable"); return 2; }

        NSWorkspaceOpenConfiguration *config = NSWorkspaceOpenConfiguration.configuration;
        config.createsNewApplicationInstance = YES;
        config.activates = NO;
        config.arguments = @[@"-ApplePersistenceIgnoreState", @"YES"];
        NSArray *existing = [NSRunningApplication runningApplicationsWithBundleIdentifier:bundleID];
        [workspace openApplicationAtURL:appURL configuration:config
                      completionHandler:^(NSRunningApplication *instance, NSError *error) {
            if (!instance || error || [existing containsObject:instance]) {
                NSLog(@"Could not obtain a separate Keynote instance: %@", error);
                exit(2);
            }
            SBApplication<KeynoteApp> *app =
                [SBApplication applicationWithProcessIdentifier:instance.processIdentifier];
            app.timeout = 1800;  // Scripting Bridge uses ticks of 1/60 second.
            id<KeynoteDocument> document = [app open:source];
            if (!document || app.documents.count != 1) {
                NSLog(@"Keynote could not open the review copy: %@", app.lastError);
                if (app.documents.count == 0) [instance terminate];
                exit(3);
            }
            [document exportTo:output as:'Kpdf' withProperties:@{}];
            BOOL exported = !app.lastError && [NSFileManager.defaultManager fileExistsAtPath:output.path];
            if (!exported) NSLog(@"Keynote PDF export failed: %@", app.lastError);
            if (app.documents.count == 1) [instance terminate];
            exit(exported ? 0 : 4);
        }];
        [NSRunLoop.currentRunLoop run];
    }
    return 0;
}
