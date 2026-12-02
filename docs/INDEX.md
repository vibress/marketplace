# Unified extension discovery — review-only

This repository indexes exact source snapshots from [Themes](https://github.com/vibress/themes) and [Plugins](https://github.com/vibress/plugins). The initial pointers name the current review candidates, not merged or published catalogs. No installation links or package binaries are exposed. Core remains responsible for runtime validation and authorization; V1 plugin code is trusted bundled code, not arbitrary uploaded packages.

The index pins repository, revision, path and Git blob ID. Reviewers must independently verify commit-to-blob binding and source authority. A Git blob ID is a byte identity, not a release signature. The optional offline checker reads explicitly supplied local snapshots, verifies their Git blob IDs and counts unapproved candidates. It does not fetch, execute, authenticate, review or publish a package, nor substitute for upstream catalog validators. Use exact bytes from the pinned commits; no mutable branch imports. Update all pins in a reviewed change.

```sh
python3 -B scripts/check_index.py
python3 -B scripts/check_index.py --themes "$PINNED_THEMES_JSON" --plugins "$PINNED_PLUGINS_JSON"
python3 -B -m unittest discover -s tests -v
```

Before any public marketplace service, approve the architecture, threat model, publisher identity, artifact signing and revocation, license and moderation, version compatibility, authenticated operator workflow, security response, auditability and data protection. Payments and billing require separate decisions and implementation. A passed index check cannot activate or approve an extension. No service, payments, remote installation or distribution is supplied here.

## العربية

فهرس موحد للثيمات والإضافات يربط بيانات المراجعة بمراجعات Git وبصمات الملفات.
المؤشرات الحالية تخص فروع مراجعة غير مدمجة، وليست كتالوجات معتمدة. يتحقق
الفحص من النسخ المحلية ويحسب المرشحين فقط. لا ينزّل الحزم أو يشغّلها أو يمنح
صلاحيات أو ينشرها. يتطلب السوق الفعلي اعتماد نموذج الثقة والنشر والأمان
والتراخيص وسياسة الإلغاء والمراجعة، واختبارات Core الحقيقية.
