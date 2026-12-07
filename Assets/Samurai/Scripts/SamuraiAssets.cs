using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Samurai
{
    /// <summary>Charge les sprites depuis Resources/Samurai et les range par animation.</summary>
    public static class SamuraiAssets
    {
        static readonly Dictionary<string, Dictionary<string, Sprite[]>> cache = new Dictionary<string, Dictionary<string, Sprite[]>>();
        public static Material SpriteMaterial;

        /// <summary>Retourne { "walk_down" : [frames...] } pour un dossier (ex: "Samurai/T1").</summary>
        public static Dictionary<string, Sprite[]> Load(string folder)
        {
            if (cache.TryGetValue(folder, out var d)) return d;
            d = new Dictionary<string, Sprite[]>();
            var all = Resources.LoadAll<Sprite>(folder);
            foreach (var g in all.Where(IsFrame).GroupBy(s => s.name.Substring(0, s.name.LastIndexOf('_'))))
            {
                d[g.Key] = g.OrderBy(s => int.Parse(s.name.Substring(s.name.LastIndexOf('_') + 1))).ToArray();
            }
            cache[folder] = d;
            return d;
        }

        static bool IsFrame(Sprite s)
        {
            int i = s.name.LastIndexOf('_');
            return i > 0 && int.TryParse(s.name.Substring(i + 1), out _);
        }

        public static Sprite Single(string path) => Resources.Load<Sprite>(path);

        public static SpriteRenderer NewRenderer(GameObject go, Sprite s, int order = 0)
        {
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = s;
            sr.sortingOrder = order;
            if (SpriteMaterial != null) sr.sharedMaterial = SpriteMaterial;
            return sr;
        }
    }
}
