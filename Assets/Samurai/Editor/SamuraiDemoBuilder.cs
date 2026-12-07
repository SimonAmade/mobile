using System;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Samurai.EditorTools
{
    [Serializable] public class MapObj { public string name; public float x, y, cw, ch; }
    [Serializable] public class MapRect { public float x, y, w, h; }
    [Serializable] public class MapPt { public float x, y; }
    [Serializable] public class MapData { public int width, height; public MapObj[] objects; public MapRect[] colliders; public MapPt[] slimes; public MapPt player; }

    public static class SamuraiDemoBuilder
    {
        const string Root = "Assets/Samurai";

        [MenuItem("Samurai/Construire la démo")]
        public static void Build()
        {
            // 1. réimporte les images avec les réglages pixel art
            AssetDatabase.ImportAsset(Root + "/Resources", ImportAssetOptions.ImportRecursive | ImportAssetOptions.ForceUpdate);
            AssetDatabase.Refresh();

            var json = Resources.Load<TextAsset>("Samurai/Map/map");
            if (json == null) { EditorUtility.DisplayDialog("Samurai", "map.json introuvable dans Assets/Samurai/Resources/Samurai/Map", "OK"); return; }
            var map = JsonUtility.FromJson<MapData>(json.text);

            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var mat = UnlitMaterial();

            // 2. caméra
            var camGo = new GameObject("Main Camera");
            camGo.tag = "MainCamera";
            var cam = camGo.AddComponent<Camera>();
            cam.orthographic = true;
            cam.orthographicSize = 5.625f;            // 180 px de haut à l'écran (16 px par tuile)
            cam.backgroundColor = new Color32(79, 184, 58, 255);
            cam.clearFlags = CameraClearFlags.SolidColor;
            camGo.transform.position = new Vector3(0, 0, -10);
            camGo.AddComponent<AudioListener>();
            var follow = camGo.AddComponent<CameraFollow>();
            float hw = map.width / 2f, hh = map.height / 2f;
            follow.mapMin = new Vector2(-hw, -hh); follow.mapMax = new Vector2(hw, hh);

            // 3. sol
            var ground = new GameObject("Sol");
            var gsr = ground.AddComponent<SpriteRenderer>();
            gsr.sprite = Resources.Load<Sprite>("Samurai/Map/ground");
            gsr.sharedMaterial = mat; gsr.sortingOrder = -32000;

            // 4. décor
            var decor = new GameObject("Décor").transform;
            foreach (var o in map.objects)
            {
                var go = new GameObject(o.name);
                go.transform.SetParent(decor);
                go.transform.position = new Vector3(o.x, o.y, 0);
                var sr = go.AddComponent<SpriteRenderer>();
                sr.sprite = Resources.Load<Sprite>("Samurai/Map/" + o.name);
                sr.sharedMaterial = mat;
                var ys = go.AddComponent<YSort>(); ys.isStatic = true;
                var bc = go.AddComponent<BoxCollider2D>();
                bc.size = new Vector2(o.cw, o.ch); bc.offset = new Vector2(0, o.ch / 2f - 0.1f);
                go.isStatic = true;
            }
            var walls = new GameObject("Collisions").transform;
            foreach (var r in map.colliders)
            {
                var go = new GameObject("mur");
                go.transform.SetParent(walls);
                go.transform.position = new Vector3(r.x, r.y, 0);
                go.AddComponent<BoxCollider2D>().size = new Vector2(r.w, r.h);
                go.isStatic = true;
            }

            // 5. joueur
            var player = new GameObject("Samouraï");
            player.transform.position = new Vector3(map.player.x, map.player.y, 0);
            var psr = player.AddComponent<SpriteRenderer>(); psr.sharedMaterial = mat;
            psr.sprite = Resources.Load<Sprite>("Samurai/T1/idle_down_0");
            player.AddComponent<YSort>();
            var prb = player.AddComponent<Rigidbody2D>();
            prb.gravityScale = 0; prb.constraints = RigidbodyConstraints2D.FreezeRotation;
            prb.interpolation = RigidbodyInterpolation2D.Interpolate;
            prb.collisionDetectionMode = CollisionDetectionMode2D.Continuous;
            var pc = player.AddComponent<CapsuleCollider2D>();
            pc.direction = CapsuleDirection2D.Horizontal; pc.size = new Vector2(0.7f, 0.4f); pc.offset = new Vector2(0, 0.1f);
            var ctrl = player.AddComponent<PlayerController>();
            AddShadow(player.transform, mat, 1.0f);
            follow.target = player.transform;

            // 6. slimes
            var mobs = new GameObject("Slimes").transform;
            var slimeSprite = Resources.Load<Sprite>("Samurai/FX/slime_0");
            foreach (var s in map.slimes)
            {
                var go = new GameObject("Slime");
                go.transform.SetParent(mobs);
                go.transform.position = new Vector3(s.x, s.y, 0);
                var sr = go.AddComponent<SpriteRenderer>(); sr.sprite = slimeSprite; sr.sharedMaterial = mat;
                go.AddComponent<YSort>();
                var rb = go.AddComponent<Rigidbody2D>(); rb.gravityScale = 0; rb.constraints = RigidbodyConstraints2D.FreezeRotation; rb.mass = 0.5f;
                var cc = go.AddComponent<CircleCollider2D>(); cc.radius = 0.35f; cc.offset = new Vector2(0, 0.25f);
                go.AddComponent<Slime>();
                AddShadow(go.transform, mat, 0.9f);
            }

            // 7. interface tactile
            BuildUI(ctrl);

            // 8. sauvegarde
            System.IO.Directory.CreateDirectory(Root + "/Scenes");
            string path = Root + "/Scenes/Demo.unity";
            EditorSceneManager.SaveScene(scene, path);
            var list = new System.Collections.Generic.List<EditorBuildSettingsScene>(EditorBuildSettings.scenes);
            if (!list.Exists(x => x.path == path)) list.Insert(0, new EditorBuildSettingsScene(path, true));
            EditorBuildSettings.scenes = list.ToArray();
            EditorUtility.DisplayDialog("Samurai", "Démo construite ! Appuie sur Play.\n\nClavier : ZQSD / flèches pour bouger, J ou Espace pour attaquer, K pour le tourbillon, T pour changer de katana.", "Let's go");
        }

        static Material UnlitMaterial()
        {
            // Sprites non éclairés : rendu identique quel que soit le pipeline (on ajoutera les lumières 2D ensuite)
            var m = AssetDatabase.LoadAssetAtPath<Material>("Packages/com.unity.render-pipelines.universal/Runtime/Materials/Sprite-Unlit-Default.mat");
            if (m != null) return m;
            var sh = Shader.Find("Universal Render Pipeline/2D/Sprite-Unlit-Default") ?? Shader.Find("Sprites/Default");
            string p = Root + "/SpriteUnlit.mat";
            m = AssetDatabase.LoadAssetAtPath<Material>(p);
            if (m == null) { m = new Material(sh); AssetDatabase.CreateAsset(m, p); }
            return m;
        }

        static void AddShadow(Transform parent, Material mat, float scale)
        {
            var go = new GameObject("Ombre");
            go.transform.SetParent(parent, false);
            go.transform.localPosition = new Vector3(0, 0.05f, 0);
            go.transform.localScale = Vector3.one * scale;
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = Resources.Load<Sprite>("Samurai/FX/shadow"); sr.sharedMaterial = mat;
            var ys = go.AddComponent<YSort>(); ys.offset = -20;
        }

        static void BuildUI(PlayerController ctrl)
        {
            var canvasGo = new GameObject("Interface", typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            var canvas = canvasGo.GetComponent<Canvas>(); canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            var scaler = canvasGo.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1280, 720); scaler.matchWidthOrHeight = 0.5f;

            var es = new GameObject("EventSystem", typeof(EventSystem));
#if ENABLE_INPUT_SYSTEM
            es.AddComponent<UnityEngine.InputSystem.UI.InputSystemUIInputModule>();
#else
            es.AddComponent<StandaloneInputModule>();
#endif
            var knobSprite = AssetDatabase.GetBuiltinExtraResource<Sprite>("UI/Skin/Knob.psd");
            var bgSprite = AssetDatabase.GetBuiltinExtraResource<Sprite>("UI/Skin/UISprite.psd");
            var font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");

            // joystick
            var joy = Img("Joystick", canvasGo.transform, knobSprite, new Color(1, 1, 1, 0.18f), new Vector2(0, 0), new Vector2(190, 190), new Vector2(260, 260));
            var knob = Img("Pouce", joy.transform, knobSprite, new Color(1, 1, 1, 0.45f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(110, 110));
            var vj = joy.AddComponent<VirtualJoystick>(); vj.knob = (RectTransform)knob.transform; vj.radius = 95;
            ctrl.joystick = vj;

            // boutons
            Button(canvasGo.transform, knobSprite, font, "ATTAQUE", new Color(0.75f, 0.2f, 0.3f, 0.75f), new Vector2(-150, 150), 170, ActionButton.Action.Attack);
            Button(canvasGo.transform, knobSprite, font, "TOURBILLON", new Color(0.2f, 0.55f, 0.9f, 0.75f), new Vector2(-330, 110), 120, ActionButton.Action.Spin);
            Button(canvasGo.transform, knobSprite, font, "KATANA", new Color(0.9f, 0.7f, 0.2f, 0.75f), new Vector2(-200, 320), 110, ActionButton.Action.NextTier);

            // barre de vie
            var frame = Img("Vie", canvasGo.transform, bgSprite, new Color(0.08f, 0.06f, 0.12f, 0.85f), new Vector2(0, 1), new Vector2(200, -40), new Vector2(360, 44));
            var fill = Img("Remplissage", frame.transform, bgSprite, new Color(0.85f, 0.22f, 0.27f), new Vector2(0, 0.5f), new Vector2(6, 0), new Vector2(348, 32));
            var frt = (RectTransform)fill.transform; frt.pivot = new Vector2(0, 0.5f);
            var txt = new GameObject("Texte", typeof(RectTransform), typeof(Text));
            txt.transform.SetParent(frame.transform, false);
            var t = txt.GetComponent<Text>(); t.font = font; t.fontSize = 22; t.alignment = TextAnchor.MiddleCenter; t.color = Color.white;
            var trt = (RectTransform)txt.transform; trt.anchorMin = Vector2.zero; trt.anchorMax = Vector2.one; trt.offsetMin = trt.offsetMax = Vector2.zero;
            var hb = frame.AddComponent<HealthBar>(); hb.fill = frt; hb.label = t;
        }

        static GameObject Img(string name, Transform parent, Sprite s, Color c, Vector2 anchor, Vector2 pos, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Image));
            go.transform.SetParent(parent, false);
            var img = go.GetComponent<Image>(); img.sprite = s; img.color = c; img.type = Image.Type.Sliced;
            var rt = (RectTransform)go.transform;
            rt.anchorMin = rt.anchorMax = anchor; rt.anchoredPosition = pos; rt.sizeDelta = size;
            return go;
        }

        static void Button(Transform parent, Sprite s, Font font, string label, Color c, Vector2 pos, float size, ActionButton.Action a)
        {
            var go = Img(label, parent, s, c, new Vector2(1, 0), pos, new Vector2(size, size));
            go.GetComponent<Image>().type = Image.Type.Simple;
            go.AddComponent<ActionButton>().action = a;
            var txt = new GameObject("Texte", typeof(RectTransform), typeof(Text));
            txt.transform.SetParent(go.transform, false);
            var t = txt.GetComponent<Text>(); t.font = font; t.fontSize = 20; t.fontStyle = FontStyle.Bold;
            t.text = label; t.alignment = TextAnchor.MiddleCenter; t.color = Color.white; t.raycastTarget = false;
            var rt = (RectTransform)txt.transform; rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = rt.offsetMax = Vector2.zero;
        }
    }
}
