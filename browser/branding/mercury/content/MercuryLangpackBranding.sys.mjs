/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

import { NetUtil } from "resource://gre/modules/NetUtil.sys.mjs";

const BRAND_ROOT = "chrome://branding/content/localization/";
const MOBILE_MESSAGES = "chrome://branding/content/firefox-mobile-messages.json";

function readResource(uri) {
  return new Promise((resolve, reject) => {
    NetUtil.asyncFetch({ uri, loadUsingSystemPrincipal: true }, (stream, status) => {
      if (!Components.isSuccessCode(status)) {
        reject(Components.Exception(`Cannot read ${uri}`, status));
        return;
      }
      try {
        resolve(
          stream.available()
            ? NetUtil.readInputStreamToString(stream, stream.available(), {
                charset: "UTF-8",
              })
            : ""
        );
      } catch (error) {
        reject(error);
      }
    });
  });
}

export function restoreFirefoxMobileBranding(text, keys) {
  const ids = new Set(keys);
  return text.replace(
    /^([A-Za-z][\w-]*)[ \t]*=[\s\S]*?(?=^\S|(?![\s\S]))/gm,
    (message, id) =>
      ids.has(id)
        ? message.replace(
            /\{\s*-brand-product-name(?:\s*\([^{}]*\))?\s*\}/g,
            "Firefox"
          )
        : message
  );
}

/**
 * Keep product-owned names independent of signed Firefox language packs.
 * Only mobile-browser messages get a derived copy; the XPI is never changed.
 */
export async function createMercuryLangpackSources(
  langpackId,
  version,
  languages,
  l10nRegistrySources
) {
  const branding = new L10nFileSource(
    `mercury-branding-${langpackId}`,
    langpackId,
    languages,
    BRAND_ROOT,
    {},
    [`${BRAND_ROOT}branding/brand.ftl`]
  );
  const rules = JSON.parse(await readResource(MOBILE_MESSAGES));
  const resources = Object.entries(rules).map(([path, keys]) => [
    path.replace(/^browser\//, ""),
    keys,
  ]);
  // A fresh application build or langpack update gets fresh derived resources.
  const cacheKey = `v2-${Services.appinfo.appBuildID}-${version}`.replace(
    /[^A-Za-z0-9-]/gu,
    character => `_${character.codePointAt(0).toString(16)}_`
  );
  // Content sandboxes already allow read access to the profile's chrome tree.
  const cache = PathUtils.join(
    PathUtils.profileDir,
    "chrome",
    "mercury-langpack-branding",
    langpackId,
    cacheKey
  );
  const indexPath = PathUtils.join(cache, "index.json");
  const expected = new Set(
    languages.flatMap(locale => resources.map(([path]) => `${locale}/${path}`))
  );
  let index;
  try {
    index = await IOUtils.readJSON(indexPath);
    if (!Array.isArray(index) || index.some(path => !expected.has(path))) {
      index = null;
    }
  } catch {
    // A missing or incomplete cache is regenerated from the installed XPI.
  }

  await IOUtils.makeDirectory(cache, { ignoreExisting: true });
  if (!index) {
    index = [];
    const browserBase = l10nRegistrySources.browser;
    if (browserBase !== undefined) {
      await Promise.all(
        languages.flatMap(locale =>
          resources.map(async ([path, keys]) => {
            let original;
            try {
              original = await readResource(
                `resource://${langpackId}/${browserBase}localization/${locale}/${path}`
              );
            } catch {
              // Partial language packs may omit any of these optional files.
              return;
            }
            const updated = restoreFirefoxMobileBranding(original, keys);
            if (updated === original) {
              return;
            }
            const relative = `${locale}/${path}`;
            const destination = PathUtils.join(cache, ...relative.split("/"));
            await IOUtils.makeDirectory(PathUtils.parent(destination), {
              ignoreExisting: true,
            });
            await IOUtils.writeUTF8(destination, updated, {
              tmpPath: `${destination}.tmp`,
            });
            index.push(relative);
          })
        )
      );
    }
    index.sort();
    await IOUtils.writeJSON(indexPath, index, { tmpPath: `${indexPath}.tmp` });
  }

  const host = `mercury-${langpackId}`;
  const directory = Cc["@mozilla.org/file/local;1"].createInstance(Ci.nsIFile);
  directory.initWithPath(cache);
  Services.io
    .getProtocolHandler("resource")
    .QueryInterface(Ci.nsIResProtocolHandler)
    .setSubstitution(host, Services.io.newFileURI(directory));

  return [
    branding,
    new L10nFileSource(
      `mercury-mobile-${langpackId}`,
      langpackId,
      languages,
      `resource://${host}/{locale}/`,
      {},
      index.map(
        path =>
          `resource://${host}/${path.replace(/^ja-JP-mac\//, "ja-JP-macos/")}`
      )
    ),
  ];
}
